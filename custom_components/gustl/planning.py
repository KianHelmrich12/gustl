"""Meal planning: candidate filtering, rule-based plan and checking an AI plan.

The planner decides *which slots* to fill and *which recipes* may go there.
An AI (via AI Task) may only choose among these candidates; everything it
returns is checked again, and gaps are filled by the rule-based planner.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
import random
from typing import Any

import probatio

from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from .ai import LANGUAGE_NAMES, async_ai_available, async_generate
from .const import DOMAIN, LOGGER, Slot
from .data import GustlData
from .models import MealPlanEntry, MealStatus, Recipe
from .recipes.diet import fits_diet, matches_any
from .settings import GustlSettings

# Without a known duration a recipe is assumed to take this long.
UNKNOWN_MINUTES = 45
# Below this many free minutes no cooking is planned; leftovers are used instead.
MIN_COOKING_MINUTES = 10
# Look this far before a slot for busy calendar events.
BUSY_LOOKBACK = timedelta(hours=3)


@dataclass(slots=True, frozen=True)
class SlotRequest:
    """A slot to be planned with the minutes available for cooking."""

    day: date
    slot: Slot
    minutes: int


@dataclass(slots=True)
class Candidate:
    """A recipe that may be planned."""

    recipe: Recipe
    minutes: int
    known_duration: bool
    last_used: date | None
    disliked: bool
    uses_expiring: list[str] = field(default_factory=list)


@dataclass(slots=True)
class PlannedMeal:
    """A planned meal, before it is stored."""

    day: date
    slot: Slot
    recipe_id: str | None
    title: str
    leftovers_of: tuple[date, Slot] | None = None
    reason: str | None = None
    by_ai: bool = False

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible dict."""
        return {
            "date": self.day.isoformat(),
            "slot": self.slot.value,
            "recipe_id": self.recipe_id,
            "title": self.title,
            "leftovers": self.leftovers_of is not None,
            "reason": self.reason,
            "by_ai": self.by_ai,
        }


@dataclass(slots=True)
class PlanResult:
    """The outcome of planning."""

    meals: list[PlannedMeal] = field(default_factory=list)
    unfilled: list[SlotRequest] = field(default_factory=list)
    used_ai: bool = False
    rejected_ai: int = 0


def base_minutes(settings: GustlSettings, day: date) -> int:
    """Return the cooking time budget of a day."""
    return settings.weekend_minutes if day.weekday() >= 5 else settings.weekday_minutes


def free_minutes(
    slot_start: datetime, busy: list[tuple[datetime, datetime]], budget: int
) -> int:
    """Return the minutes free for cooking right before a slot.

    Busy events that overlap the meal itself leave no time at all; events that
    end shortly before it shorten the budget.
    """
    earliest = slot_start - BUSY_LOOKBACK
    free_from = slot_start - timedelta(minutes=budget)
    for start, end in busy:
        if start <= slot_start < end:
            return 0
        if earliest < end <= slot_start:
            free_from = max(free_from, end)
    return max(0, int((slot_start - free_from).total_seconds() // 60))


def slot_requests(
    settings: GustlSettings,
    days: list[date],
    slots: list[Slot],
    taken: set[tuple[date, Slot]],
    busy: list[tuple[datetime, datetime]],
) -> list[SlotRequest]:
    """Return the slots to plan with their time budgets."""
    requests: list[SlotRequest] = []
    for day in days:
        for slot in slots:
            if (day, slot) in taken:
                continue
            start = datetime.combine(
                day, settings.slot_times[slot], tzinfo=dt_util.get_default_time_zone()
            )
            budget = base_minutes(settings, day)
            requests.append(SlotRequest(day, slot, free_minutes(start, busy, budget)))
    return requests


def last_used(
    recipes: list[Recipe], history: list[MealPlanEntry]
) -> dict[str, date | None]:
    """Return per recipe the last day it was planned or cooked."""
    result: dict[str, date | None] = {
        r.id: dt_util.as_local(r.last_cooked_at).date() if r.last_cooked_at else None
        for r in recipes
    }
    for entry in history:
        if entry.recipe_id in result and entry.status is not MealStatus.SKIPPED:
            current = result[entry.recipe_id]
            if current is None or entry.day > current:
                result[entry.recipe_id] = entry.day
    return result


def candidates(
    settings: GustlSettings,
    recipes: list[Recipe],
    history: list[MealPlanEntry],
    expiring: dict[str, str] | None = None,
) -> list[Candidate]:
    """Return the recipes that fit the household's diet and exclusions.

    ``expiring`` maps food keys of pantry items that expire soon to their names.
    """
    used = last_used(recipes, history)
    result: list[Candidate] = []
    for recipe in recipes:
        if not recipe.ingredients or not fits_diet(recipe, settings.diet):
            continue
        if matches_any(recipe, settings.exclusions):
            continue
        duration = recipe.duration_minutes
        result.append(
            Candidate(
                recipe=recipe,
                minutes=duration or UNKNOWN_MINUTES,
                known_duration=duration is not None,
                last_used=used[recipe.id],
                disliked=bool(matches_any(recipe, settings.dislikes)),
                uses_expiring=sorted(
                    {
                        name
                        for key, name in (expiring or {}).items()
                        for line in recipe.ingredients
                        if line.food_key == key
                    }
                ),
            )
        )
    return result


def _too_recent(
    candidate: Candidate,
    day: date,
    no_repeat_days: int,
    picked: dict[str, list[date]],
) -> bool:
    days = list(picked.get(candidate.recipe.id, ()))
    if candidate.last_used is not None:
        days.append(candidate.last_used)
    return any(abs((day - used).days) < no_repeat_days for used in days)


def allowed(
    candidate: Candidate,
    request: SlotRequest,
    no_repeat_days: int,
    picked: dict[str, list[date]],
) -> bool:
    """Return whether a candidate may fill a slot."""
    return candidate.minutes <= request.minutes and not _too_recent(
        candidate, request.day, no_repeat_days, picked
    )


def _picked(meals: list[PlannedMeal]) -> dict[str, list[date]]:
    result: dict[str, list[date]] = {}
    for meal in meals:
        if meal.recipe_id and meal.leftovers_of is None:
            result.setdefault(meal.recipe_id, []).append(meal.day)
    return result


def _leftovers_for(
    request: SlotRequest, meals: list[PlannedMeal]
) -> PlannedMeal | None:
    """Return a cooked meal of the day before whose leftovers can be eaten."""
    for meal in reversed(meals):
        if (
            meal.recipe_id
            and meal.leftovers_of is None
            and timedelta(0) < request.day - meal.day <= timedelta(days=1)
            and not any(m.leftovers_of == (meal.day, meal.slot) for m in meals)
        ):
            return meal
    return None


def rule_based_plan(
    requests: list[SlotRequest],
    pool: list[Candidate],
    *,
    no_repeat_days: int,
    seed: int,
    meals: list[PlannedMeal] | None = None,
) -> PlanResult:
    """Fill slots without AI.

    Recipes that use food expiring soon come first, then those not cooked for
    the longest time; disliked ones and those without a known duration last. Ties are shuffled with a fixed seed, so a week
    is planned the same way when asked again, but weeks differ.
    """
    result = PlanResult(meals=list(meals or []))
    shuffled = list(pool)
    random.Random(seed).shuffle(shuffled)  # noqa: S311 - not for security
    ordered = sorted(
        shuffled,
        key=lambda c: (
            c.disliked,
            not c.uses_expiring,
            not c.known_duration,
            c.last_used or date.min,
        ),
    )
    done = {(m.day, m.slot) for m in result.meals}
    for request in requests:
        if (request.day, request.slot) in done:
            continue
        picked = _picked(result.meals)
        choice = next(
            (c for c in ordered if allowed(c, request, no_repeat_days, picked)), None
        )
        if request.minutes >= MIN_COOKING_MINUTES and choice is not None:
            result.meals.append(
                PlannedMeal(
                    request.day, request.slot, choice.recipe.id, choice.recipe.name
                )
            )
        elif (source := _leftovers_for(request, result.meals)) is not None:
            result.meals.append(
                PlannedMeal(
                    request.day,
                    request.slot,
                    source.recipe_id,
                    source.title,
                    leftovers_of=(source.day, source.slot),
                )
            )
        else:
            result.unfilled.append(request)
    result.meals.sort(key=lambda m: (m.day, list(Slot).index(m.slot)))
    return result


def check_ai_plan(
    answer: dict[str, Any],
    requests: list[SlotRequest],
    pool: list[Candidate],
    *,
    no_repeat_days: int,
) -> tuple[list[PlannedMeal], int]:
    """Return the valid meals of an AI answer and the number of rejected ones."""
    by_slot = {(r.day.isoformat(), r.slot.value): r for r in requests}
    by_id = {c.recipe.id: c for c in pool}
    meals: list[PlannedMeal] = []
    rejected = 0
    raw_meals = answer.get("meals")
    for item in raw_meals if isinstance(raw_meals, list) else []:
        if not isinstance(item, dict):
            rejected += 1
            continue
        request = by_slot.pop((str(item.get("date")), str(item.get("slot"))), None)
        candidate = by_id.get(str(item.get("recipe_id")))
        if request is None or candidate is None:
            rejected += 1
            continue
        reason = str(item["reason"])[:200] if item.get("reason") else None
        if item.get("leftovers"):
            source = next(
                (
                    m
                    for m in meals
                    if m.recipe_id == candidate.recipe.id
                    and m.leftovers_of is None
                    and timedelta(0) < request.day - m.day <= timedelta(days=2)
                ),
                None,
            )
            if source is None:
                rejected += 1
                by_slot[(request.day.isoformat(), request.slot.value)] = request
                continue
            meals.append(
                PlannedMeal(
                    request.day,
                    request.slot,
                    candidate.recipe.id,
                    candidate.recipe.name,
                    leftovers_of=(source.day, source.slot),
                    reason=reason,
                    by_ai=True,
                )
            )
            continue
        if not allowed(candidate, request, no_repeat_days, _picked(meals)):
            rejected += 1
            by_slot[(request.day.isoformat(), request.slot.value)] = request
            continue
        meals.append(
            PlannedMeal(
                request.day,
                request.slot,
                candidate.recipe.id,
                candidate.recipe.name,
                reason=reason,
                by_ai=True,
            )
        )
    return meals, rejected


def to_entries(
    meals: list[PlannedMeal], existing: dict[tuple[date, Slot], MealPlanEntry]
) -> list[MealPlanEntry]:
    """Turn planned meals into plan entries, linking leftovers to their source."""
    entries: dict[tuple[date, Slot], MealPlanEntry] = {}
    for meal in meals:
        old = existing.get((meal.day, meal.slot))
        entry = MealPlanEntry(
            day=meal.day,
            slot=meal.slot.value,
            title=meal.title,
            recipe_id=meal.recipe_id,
            note=meal.reason,
        )
        if old is not None:
            entry.uid = old.uid
        entries[(meal.day, meal.slot)] = entry
    for meal in meals:
        if meal.leftovers_of is None:
            continue
        source = entries.get(meal.leftovers_of) or existing.get(meal.leftovers_of)
        if source is not None:
            source.cook_double = True
            entries[(meal.day, meal.slot)].leftovers_from = source.uid
            entries[meal.leftovers_of] = source
    return list(entries.values())


async def async_busy_times(
    hass: HomeAssistant, calendars: list[str], start: date, end: date
) -> list[tuple[datetime, datetime]]:
    """Return busy times from HA calendars (e.g. work or appointments)."""
    if not calendars:
        return []
    tz = dt_util.get_default_time_zone()
    try:
        response = await hass.services.async_call(
            "calendar",
            "get_events",
            {
                "entity_id": calendars,
                "start_date_time": datetime.combine(start, time.min, tzinfo=tz),
                "end_date_time": datetime.combine(
                    end + timedelta(days=1), time.min, tzinfo=tz
                ),
            },
            blocking=True,
            return_response=True,
        )
    except HomeAssistantError as err:
        LOGGER.warning("Could not read busy calendars: %s", err)
        return []
    busy: list[tuple[datetime, datetime]] = []
    for result in (response or {}).values():
        events = result.get("events") if isinstance(result, dict) else None
        for event in events if isinstance(events, list) else []:
            if not isinstance(event, dict):
                continue
            raw_start, raw_end = str(event.get("start", "")), str(event.get("end", ""))
            # All-day events (dates only) do not block cooking time.
            if "T" not in raw_start or "T" not in raw_end:
                continue
            event_start = dt_util.parse_datetime(raw_start)
            event_end = dt_util.parse_datetime(raw_end)
            if event_start is None or event_end is None:
                continue
            busy.append((dt_util.as_local(event_start), dt_util.as_local(event_end)))
    return busy


def ai_instructions(
    settings: GustlSettings,
    requests: list[SlotRequest],
    pool: list[Candidate],
    wishes: str | None,
    language: str,
) -> str:
    """Return the instructions for an AI plan."""
    slot_lines = "\n".join(
        f"- {r.day.isoformat()} ({r.day.strftime('%A')}) {r.slot.value}: "
        f"{r.minutes} min available"
        for r in requests
    )
    recipe_lines = "\n".join(
        f"- id={c.recipe.id} | {c.recipe.name} | {c.minutes} min"
        f"{'' if c.known_duration else ' (estimated)'}"
        f" | tags: {', '.join(c.recipe.tags[:6]) or '-'}"
        f" | last eaten: {c.last_used.isoformat() if c.last_used else 'never'}"
        f"{' | contains disliked food' if c.disliked else ''}"
        f"{' | uses food that expires soon: ' + ', '.join(c.uses_expiring) if c.uses_expiring else ''}"
        for c in pool
    )
    text = (
        "Plan meals for a household. Use only recipes from the list (by id) and "
        "only the listed slots. A recipe must fit the available minutes and must "
        f"not repeat within {settings.no_repeat_days} days. Prefer variety "
        "(cuisines, main ingredients), seasonal food and recipes not eaten for a "
        "long time; use food that expires soon first; avoid disliked food. When little time is available, you may set "
        "leftovers=true to reuse a recipe cooked on the day before (same recipe "
        "id). Leave a slot out if nothing fits. Give a short reason per meal in "
        f"{language}.\n"
        f"Household size: {settings.household_size}.\n\nSlots:\n{slot_lines}\n\n"
        f"Recipes:\n{recipe_lines}"
    )
    if wishes:
        text += f"\n\nWishes of the household: {wishes}"
    return text


PLAN_STRUCTURE = probatio.Schema(
    {
        probatio.Required("meals"): [
            {
                probatio.Required("date", description="YYYY-MM-DD"): str,
                probatio.Required("slot"): str,
                probatio.Required("recipe_id"): str,
                probatio.Optional("leftovers"): bool,
                probatio.Optional("reason"): str,
            }
        ]
    }
)


async def async_plan(
    hass: HomeAssistant,
    data: GustlData,
    *,
    start: date,
    days: int,
    slots: list[Slot] | None = None,
    wishes: str | None = None,
    overwrite: bool = False,
    use_ai: bool | None = None,
    context: Context | None = None,
) -> tuple[PlanResult, list[MealPlanEntry]]:
    """Plan meals and return the result with the plan entries to store.

    ``use_ai=None`` uses AI when it is set up and falls back to the rule-based
    planner if it fails; ``True`` requires AI and ``False`` never uses it.
    """
    settings = data.settings
    day_list = [start + timedelta(days=offset) for offset in range(days)]
    end = day_list[-1]
    wanted = [s for s in Slot if s in (slots or settings.slots)]
    existing = {
        (e.day, Slot(e.slot)): e
        for e in data.plan.between(start, end)
        if e.slot in {s.value for s in Slot}
    }
    taken = set() if overwrite else set(existing)

    registry = er.async_get(hass)
    calendars = [
        entity_id
        for entity_id in settings.busy_calendars
        if (reg := registry.async_get(entity_id)) is None or reg.platform != DOMAIN
    ]
    busy = await async_busy_times(hass, calendars, start, end)
    requests = slot_requests(settings, day_list, wanted, taken, busy)
    planned = {(r.day, r.slot) for r in requests}

    margin = timedelta(days=max(settings.no_repeat_days, 1))
    history = [
        e
        for e in data.plan.between(start - margin, end + margin)
        if (e.day, e.slot) not in {(d, s.value) for d, s in planned}
    ]
    expiring = {
        item.food_key: item.summary
        for item in data.pantry.expiring(start, max(settings.expiry_days, days))
        if item.food_key
    }
    pool = candidates(settings, data.recipes.recipes, history, expiring)

    result = PlanResult()
    ai_meals: list[PlannedMeal] = []
    use_ai_now = async_ai_available(hass, settings) if use_ai is None else use_ai
    if use_ai_now and pool and requests:
        try:
            answer = await async_generate(
                hass,
                settings,
                task_name="Gustl: plan meals",
                instructions=ai_instructions(
                    settings,
                    requests,
                    pool,
                    wishes,
                    LANGUAGE_NAMES.get(settings.language, settings.language),
                ),
                structure=PLAN_STRUCTURE,
                context=context,
            )
        except HomeAssistantError as err:
            if use_ai:
                raise
            LOGGER.warning("AI planning failed, using rule-based plan: %s", err)
        else:
            ai_meals, result.rejected_ai = check_ai_plan(
                answer, requests, pool, no_repeat_days=settings.no_repeat_days
            )
            result.used_ai = True
            if result.rejected_ai:
                LOGGER.debug("Rejected %s meals of the AI plan", result.rejected_ai)

    filled = rule_based_plan(
        requests,
        pool,
        no_repeat_days=settings.no_repeat_days,
        seed=start.toordinal(),
        meals=ai_meals,
    )
    result.meals = filled.meals
    result.unfilled = filled.unfilled
    return result, to_entries(result.meals, existing)


def next_meal(data: GustlData, now: datetime) -> tuple[MealPlanEntry, datetime] | None:
    """Return the next planned meal that has not ended yet, with its start."""
    settings = data.settings
    duration = timedelta(minutes=settings.meal_duration)
    today = now.date()
    for entry in data.plan.between(today, today + timedelta(days=30)):
        if entry.status is not MealStatus.PLANNED or entry.slot not in Slot:
            continue
        start = datetime.combine(
            entry.day, settings.slot_times[Slot(entry.slot)], tzinfo=now.tzinfo
        )
        if start + duration > now:
            return entry, start
    return None
