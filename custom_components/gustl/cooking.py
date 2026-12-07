"""Cooking mode: step-by-step guidance with timers.

A cooking session lives in memory only; it ends with a restart or reload, like
the timers of the cooking timer list.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.core import CALLBACK_TYPE, Context, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.util import dt as dt_util

from .const import (
    DOMAIN,
    EVENT_COOKING_FINISHED,
    EVENT_COOKING_STARTED,
    EVENT_COOKING_STEP,
    LOGGER,
)
from .models import MealStatus, Recipe
from .pantry import apply as apply_pantry, consume
from .recipes.ingredients import format_ingredient
from .recipes.scaling import scale_ingredients
from .settings import GustlSettings
from .storage import (
    NotFoundError,
    PantryRepository,
    PlanRepository,
    RecipeRepository,
)

if TYPE_CHECKING:
    from homeassistant.components.timer_list import TimerListEntity


@dataclass(slots=True)
class CookingSession:
    """The recipe being cooked."""

    recipe: Recipe
    servings: float
    meal_uid: str | None
    step: int = 0
    started_at: datetime = field(default_factory=dt_util.utcnow)
    timers: dict[int, str] = field(default_factory=dict)


class CookingManager:
    """Runs the cooking mode of a Gustl entry."""

    def __init__(
        self,
        hass: HomeAssistant,
        settings: GustlSettings,
        recipes: RecipeRepository,
        plan: PlanRepository,
        pantry: PantryRepository,
    ) -> None:
        """Initialize."""
        self._hass = hass
        self._settings = settings
        self._recipes = recipes
        self._plan = plan
        self._pantry = pantry
        self.session: CookingSession | None = None
        self.timer_list: TimerListEntity | None = None
        self._listeners: list[Callable[[], None]] = []

    @callback
    def async_add_listener(self, listener: Callable[[], None]) -> CALLBACK_TYPE:
        """Call ``listener`` on every change."""
        self._listeners.append(listener)

        @callback
        def remove() -> None:
            self._listeners.remove(listener)

        return remove

    @callback
    def _notify(self) -> None:
        for listener in list(self._listeners):
            listener()

    def _require(self) -> CookingSession:
        if self.session is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="not_cooking"
            )
        return self.session

    async def async_start(
        self,
        recipe: Recipe,
        *,
        servings: float | None = None,
        meal_uid: str | None = None,
        context: Context | None = None,
    ) -> CookingSession:
        """Start cooking a recipe at its first step."""
        if not recipe.steps:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="recipe_has_no_steps",
                translation_placeholders={"name": recipe.name},
            )
        self.session = CookingSession(
            recipe=recipe,
            servings=servings or self._settings.household_size,
            meal_uid=meal_uid,
        )
        self._hass.bus.async_fire(
            EVENT_COOKING_STARTED,
            {
                "recipe_id": recipe.id,
                "recipe": recipe.name,
                "servings": self.session.servings,
                "meal_uid": meal_uid,
            },
            context=context,
        )
        await self._async_step_changed(context)
        return self.session

    async def async_goto(self, step: int, context: Context | None = None) -> None:
        """Go to a step (0-based); out-of-range values are clamped."""
        session = self._require()
        step = max(0, min(step, len(session.recipe.steps) - 1))
        if step == session.step:
            return
        session.step = step
        await self._async_step_changed(context)

    async def async_move(self, delta: int, context: Context | None = None) -> None:
        """Go forward or back."""
        session = self._require()
        await self.async_goto(session.step + delta, context)

    async def async_start_timer(self, step: int | None = None) -> str:
        """Start a timer for a step with a duration; return its id."""
        session = self._require()
        index = session.step if step is None else step
        if not 0 <= index < len(session.recipe.steps):
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="invalid_step"
            )
        duration = session.recipe.steps[index].duration_s
        if not duration:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="step_has_no_time"
            )
        if self.timer_list is None:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="no_timer_list"
            )
        timer_id = await self.timer_list.async_create_timer(
            name=f"{session.recipe.name} – {index + 1}",
            duration=timedelta(seconds=duration),
        )
        session.timers[index] = timer_id
        self._notify()
        return timer_id

    async def async_finish(
        self, *, cooked: bool = True, context: Context | None = None
    ) -> None:
        """End cooking; mark the recipe (and the planned meal) as cooked."""
        session = self._require()
        if cooked:
            recipe = session.recipe
            recipe.last_cooked_at = dt_util.utcnow()
            self._recipes.async_save(recipe)
            if session.meal_uid:
                try:
                    meal = self._plan.get(session.meal_uid)
                except NotFoundError:
                    pass
                else:
                    meal.status = MealStatus.COOKED
                    self._plan.async_save(meal)
            if self._settings.consume_pantry:
                apply_pantry(
                    self._pantry,
                    consume(
                        scale_ingredients(recipe, session.servings),
                        self._pantry.items,
                        self._settings.language,
                    ),
                )
        self._hass.bus.async_fire(
            EVENT_COOKING_FINISHED,
            {
                "recipe_id": session.recipe.id,
                "recipe": session.recipe.name,
                "name": session.recipe.name,
                "cooked": cooked,
            },
            context=context,
        )
        self.session = None
        self._notify()

    async def _async_step_changed(self, context: Context | None) -> None:
        session = self._require()
        step = session.recipe.steps[session.step]
        variables = {
            "recipe_id": session.recipe.id,
            "recipe": session.recipe.name,
            "step": session.step + 1,
            "total_steps": len(session.recipe.steps),
            "text": step.text,
            "duration_s": step.duration_s,
            "temperature_c": step.temperature_c,
        }
        self._hass.bus.async_fire(EVENT_COOKING_STEP, variables, context=context)
        if script := self._settings.step_script:
            # Kitchen appliances: e.g. preheat the oven to temperature_c.
            try:
                await self._hass.services.async_call(
                    "script",
                    "turn_on",
                    {"entity_id": script, "variables": variables},
                    blocking=False,
                    context=context,
                )
            except HomeAssistantError as err:
                LOGGER.warning("Could not run step script %s: %s", script, err)
        self._notify()

    def as_dict(self) -> dict[str, Any]:
        """Return the cooking state for the frontend and responses."""
        session = self.session
        if session is None:
            return {"active": False}
        recipe = session.recipe
        language = self._settings.language
        return {
            "active": True,
            "recipe_id": recipe.id,
            "recipe": recipe.name,
            "servings": session.servings,
            "step": session.step + 1,
            "total_steps": len(recipe.steps),
            "started_at": session.started_at.isoformat(),
            "meal_uid": session.meal_uid,
            "ingredients": [
                format_ingredient(line, language)
                for line in scale_ingredients(recipe, session.servings)
            ],
            "steps": [
                {
                    "text": step.text,
                    "group": step.group,
                    "duration_s": step.duration_s,
                    "temperature_c": step.temperature_c,
                    "timer_id": session.timers.get(index),
                }
                for index, step in enumerate(recipe.steps)
            ],
        }
