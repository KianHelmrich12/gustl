"""Gustl tools for voice assistants (Assist API).

The tools call the Gustl actions where possible, so validation, events and
behavior are the same as in automations.
"""

from __future__ import annotations

import difflib
from typing import Any, cast, override

import probatio

from homeassistant.components.llm import LLMTools
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv, llm
from homeassistant.util import dt as dt_util
from homeassistant.util.json import JsonObjectType

from .const import DOMAIN, Slot
from .data import GustlConfigEntry, GustlData
from .models import Recipe
from .recipes.diet import fits_diet, matches_any
from .recipes.ingredients import food_key
from .services import GustlService
from .shopping import manual_item

_READ_ONLY = llm.ToolAnnotations(
    read_only=True, destructive=False, idempotent=True, open_world=False
)
_WRITE = llm.ToolAnnotations(
    read_only=False, destructive=False, idempotent=False, open_world=False
)
_SLOTS = [s.value for s in Slot]
_STR_LIST = probatio.All(cv.ensure_list, [cv.string])


def _loaded_entry(hass: HomeAssistant) -> GustlConfigEntry | None:
    entries: list[GustlConfigEntry] = hass.config_entries.async_loaded_entries(DOMAIN)
    return entries[0] if entries else None


def resolve_recipe(data: GustlData, value: str) -> tuple[Recipe | None, list[str]]:
    """Find a recipe by id or (fuzzy) name; return it or close names."""
    value = value.strip()
    recipes = data.recipes.recipes
    for recipe in recipes:
        if value in (recipe.id, recipe.name) or (
            recipe.name.casefold() == value.casefold()
        ):
            return recipe, []
    names = {r.name.casefold(): r for r in recipes}
    contained = [r for r in recipes if value.casefold() in r.name.casefold()]
    if len(contained) == 1:
        return contained[0], []
    close = difflib.get_close_matches(value.casefold(), list(names), n=3, cutoff=0.6)
    if close and not contained:
        best = difflib.SequenceMatcher(None, value.casefold(), close[0]).ratio()
        # Accept a single or a clearly best match, e.g. a typo or speech error.
        if len(close) == 1 or best >= 0.85:
            return names[close[0]], []
    suggestions = [r.name for r in contained[:5]] or [names[c].name for c in close]
    return None, suggestions


def _ok(data: dict[str, Any], *, error: bool = False) -> llm.ToolResult:
    return llm.ToolResult(data=cast(JsonObjectType, data), error=error)


def _error(message: str, **extra: Any) -> llm.ToolResult:
    return _ok({"error": message, **extra}, error=True)


class _GustlTool(llm.Tool):
    """Base class: validates arguments and reports errors to the LLM."""

    integration = DOMAIN

    @override
    async def async_call(
        self,
        hass: HomeAssistant,
        tool_input: llm.ToolInput,
        llm_context: llm.LLMContext,
    ) -> llm.ToolResult:
        if (entry := _loaded_entry(hass)) is None:
            return _error("Gustl is not loaded")
        try:
            args = self.parameters(tool_input.tool_args)
        except probatio.Invalid as err:
            return _error(f"Invalid arguments: {err}")
        try:
            return await self._async_run(hass, entry.runtime_data, args, llm_context)
        except HomeAssistantError as err:
            return _error(str(err))

    async def _async_run(
        self,
        hass: HomeAssistant,
        data: GustlData,
        args: dict[str, Any],
        llm_context: llm.LLMContext,
    ) -> llm.ToolResult:
        raise NotImplementedError

    async def _service(
        self,
        hass: HomeAssistant,
        service: GustlService,
        service_data: dict[str, Any],
        llm_context: llm.LLMContext,
    ) -> dict[str, Any]:
        response = await hass.services.async_call(
            DOMAIN,
            service,
            service_data,
            blocking=True,
            return_response=True,
            context=llm_context.context,
        )
        return dict(response or {})


class SearchRecipesTool(_GustlTool):
    """Search the recipe collection."""

    name = f"{DOMAIN}__search_recipes"
    title = "Search recipes"
    description = (
        "Search the household's recipe collection by text, ingredients or maximum "
        "total time. Returns recipe ids, names, times and tags."
    )
    parameters = probatio.Schema(
        {
            probatio.Optional("query", description="Text in name or tags"): cv.string,
            probatio.Optional(
                "ingredients", description="All of these must be used"
            ): _STR_LIST,
            probatio.Optional("max_minutes"): probatio.All(
                probatio.Coerce(int), probatio.Range(min=1)
            ),
        }
    )
    annotations = _READ_ONLY

    @override
    async def _async_run(
        self,
        hass: HomeAssistant,
        data: GustlData,
        args: dict[str, Any],
        llm_context: llm.LLMContext,
    ) -> llm.ToolResult:
        return _ok(
            await self._service(
                hass, GustlService.SEARCH_RECIPES, {**args, "limit": 10}, llm_context
            )
        )


class GetRecipeTool(_GustlTool):
    """Return a recipe, optionally scaled."""

    name = f"{DOMAIN}__get_recipe"
    title = "Get recipe"
    description = (
        "Get a recipe from the collection with ingredients and steps. Give "
        "servings to scale the ingredient amounts, e.g. for guests."
    )
    parameters = probatio.Schema(
        {
            probatio.Required("recipe", description="Recipe name or id"): cv.string,
            probatio.Optional("servings"): probatio.All(
                probatio.Coerce(float), probatio.Range(min=0.25, max=100)
            ),
        }
    )
    annotations = _READ_ONLY

    @override
    async def _async_run(
        self,
        hass: HomeAssistant,
        data: GustlData,
        args: dict[str, Any],
        llm_context: llm.LLMContext,
    ) -> llm.ToolResult:
        recipe, suggestions = resolve_recipe(data, args["recipe"])
        if recipe is None:
            return _error("Recipe not found", similar=suggestions)
        response = await self._service(
            hass,
            GustlService.GET_RECIPE,
            {
                "recipe_id": recipe.id,
                **({"servings": args["servings"]} if "servings" in args else {}),
            },
            llm_context,
        )
        full: dict[str, Any] = dict(response["recipe"])
        keep = (
            "id",
            "name",
            "servings_shown",
            "ingredients_text",
            "steps",
            "total_minutes",
            "prep_minutes",
            "cook_minutes",
            "notes",
        )
        result = {k: full[k] for k in keep if k in full}
        result["steps"] = [step["text"] for step in full.get("steps", [])]
        return _ok({"recipe": result})


class GetMealPlanTool(_GustlTool):
    """Return the meal plan."""

    name = f"{DOMAIN}__get_meal_plan"
    title = "Get meal plan"
    description = (
        "Get the planned meals between two dates (default: today and the next six "
        "days)."
    )
    parameters = probatio.Schema(
        {
            probatio.Optional("start_date", description="YYYY-MM-DD"): cv.date,
            probatio.Optional("end_date", description="YYYY-MM-DD"): cv.date,
        }
    )
    annotations = _READ_ONLY

    @override
    async def _async_run(
        self,
        hass: HomeAssistant,
        data: GustlData,
        args: dict[str, Any],
        llm_context: llm.LLMContext,
    ) -> llm.ToolResult:
        response = await self._service(
            hass, GustlService.GET_MEAL_PLAN, args, llm_context
        )
        meals = [
            {
                "date": meal["day"],
                "slot": meal["slot"],
                "title": meal["title"],
                "leftovers": bool(meal.get("leftovers_from")),
                "status": meal["status"],
            }
            for meal in response.get("meals", [])
            if isinstance(meal, dict)
        ]
        return _ok({**response, "meals": meals})


class SetMealTool(_GustlTool):
    """Put a meal into the plan."""

    name = f"{DOMAIN}__set_meal"
    title = "Set meal"
    description = (
        "Plan a meal for a day: a recipe from the collection (name or id) or a free "
        "title. Replaces the meal in that slot. Set leftovers to eat leftovers of "
        "an earlier meal with the same recipe."
    )
    parameters = probatio.Schema(
        {
            probatio.Required("date", description="YYYY-MM-DD"): cv.date,
            probatio.Optional("slot"): probatio.In(_SLOTS),
            probatio.Optional("recipe", description="Recipe name or id"): cv.string,
            probatio.Optional("title", description="Free text meal"): cv.string,
            probatio.Optional("servings"): probatio.All(
                probatio.Coerce(float), probatio.Range(min=0.25, max=100)
            ),
            probatio.Optional("leftovers", default=False): cv.boolean,
        }
    )
    annotations = _WRITE

    @override
    async def _async_run(
        self,
        hass: HomeAssistant,
        data: GustlData,
        args: dict[str, Any],
        llm_context: llm.LLMContext,
    ) -> llm.ToolResult:
        service_data: dict[str, Any] = {
            "date": args["date"],
            "slot": args.get("slot", data.settings.slots[-1].value),
            "leftovers": args["leftovers"],
        }
        if "recipe" in args:
            recipe, suggestions = resolve_recipe(data, args["recipe"])
            if recipe is None and "title" not in args:
                return _error(
                    "Recipe not found; give a title to plan it as free text",
                    similar=suggestions,
                )
            if recipe is not None:
                service_data["recipe_id"] = recipe.id
        for key in ("title", "servings"):
            if key in args:
                service_data[key] = args[key]
        response = await self._service(
            hass, GustlService.SET_MEAL, service_data, llm_context
        )
        meal: dict[str, Any] = dict(response["meal"])
        return _ok(
            {
                "planned": {
                    "date": meal["day"],
                    "slot": meal["slot"],
                    "title": meal["title"],
                    "leftovers": bool(meal["leftovers_from"]),
                }
            }
        )


class PlanMealsTool(_GustlTool):
    """Fill free slots of the plan."""

    name = f"{DOMAIN}__plan_meals"
    title = "Plan meals"
    description = (
        "Fill the free meals of the next days with recipes from the collection, "
        "respecting diet, cooking time and variety. Planned meals stay unless the "
        "user wants them replaced."
    )
    parameters = probatio.Schema(
        {
            probatio.Optional("start_date", description="YYYY-MM-DD"): cv.date,
            probatio.Optional("days", default=7): probatio.All(
                probatio.Coerce(int), probatio.Range(min=1, max=14)
            ),
            probatio.Optional(
                "wishes", description="e.g. more fish, pizza on Friday"
            ): cv.string,
            probatio.Optional("replace_planned", default=False): cv.boolean,
        }
    )
    annotations = llm.ToolAnnotations(
        read_only=False, destructive=True, idempotent=False, open_world=False
    )

    @override
    async def _async_run(
        self,
        hass: HomeAssistant,
        data: GustlData,
        args: dict[str, Any],
        llm_context: llm.LLMContext,
    ) -> llm.ToolResult:
        service_data: dict[str, Any] = {
            "days": args["days"],
            "overwrite": args["replace_planned"],
        }
        for key in ("start_date", "wishes"):
            if key in args:
                service_data[key] = args[key]
        response = await self._service(
            hass, GustlService.GENERATE_PLAN, service_data, llm_context
        )
        meals = [
            {k: meal[k] for k in ("date", "slot", "title", "leftovers", "reason")}
            for meal in response.get("meals", [])
            if isinstance(meal, dict)
        ]
        return _ok({"meals": meals, "unfilled": response.get("unfilled", [])})


class SuggestMealTool(_GustlTool):
    """Suggest recipes for ingredients at hand."""

    name = f"{DOMAIN}__suggest_meal"
    title = "Suggest meal"
    description = (
        "Suggest recipes from the collection that use the given ingredients the "
        "user has at hand; without ingredients, what is in the Gustl pantry is "
        "used. Returns the best matches with used and missing ingredients."
    )
    parameters = probatio.Schema(
        {
            probatio.Optional("ingredients"): _STR_LIST,
            probatio.Optional("max_minutes"): probatio.All(
                probatio.Coerce(int), probatio.Range(min=1)
            ),
        }
    )
    annotations = _READ_ONLY

    @override
    async def _async_run(
        self,
        hass: HomeAssistant,
        data: GustlData,
        args: dict[str, Any],
        llm_context: llm.LLMContext,
    ) -> llm.ToolResult:
        if args.get("ingredients"):
            wanted = {
                key: name for name in args["ingredients"] if (key := food_key(name))
            }
        else:
            wanted = {
                item.food_key: item.summary
                for item in data.pantry.open_items()
                if item.food_key
            }
        return _ok(
            {"suggestions": suggest_recipes(data, wanted, args.get("max_minutes"))}
        )


def suggest_recipes(
    data: GustlData, wanted: dict[str, str], max_minutes: int | None, limit: int = 5
) -> list[dict[str, Any]]:
    """Rank recipes by how many of the wanted foods (key → name) they use."""
    if not wanted:
        return []
    settings = data.settings
    ranked: list[tuple[float, Recipe, list[str], list[str]]] = []
    for recipe in data.recipes.recipes:
        if not fits_diet(recipe, settings.diet) or matches_any(
            recipe, settings.exclusions
        ):
            continue
        duration = recipe.duration_minutes
        if max_minutes is not None and duration is not None and duration > max_minutes:
            continue
        keys = [line.food_key for line in recipe.ingredients if line.food_key]
        used = [
            name
            for key, name in wanted.items()
            if any(key in k or k in key for k in keys)
        ]
        if not used:
            continue
        missing = [
            line.food
            for line in recipe.ingredients
            if line.food_key
            and not any(w in line.food_key or line.food_key in w for w in wanted)
        ]
        score = len(used) / len(wanted) + len(used) / max(len(keys), 1)
        ranked.append((score, recipe, used, missing))
    ranked.sort(key=lambda item: (-item[0], len(item[3]), item[1].name))
    return [
        {
            "recipe": recipe.name,
            "recipe_id": recipe.id,
            "total_minutes": recipe.duration_minutes,
            "uses": used,
            "missing": missing[:10],
        }
        for _, recipe, used, missing in ranked[:limit]
    ]


class AddToShoppingListTool(_GustlTool):
    """Add items to the shopping list."""

    name = f"{DOMAIN}__add_to_shopping_list"
    title = "Add to shopping list"
    description = (
        "Add items to the Gustl shopping list, one entry per item, with an amount "
        'if known, e.g. "2 l Milch".'
    )
    parameters = probatio.Schema({probatio.Required("items"): _STR_LIST})
    annotations = _WRITE

    @override
    async def _async_run(
        self,
        hass: HomeAssistant,
        data: GustlData,
        args: dict[str, Any],
        llm_context: llm.LLMContext,
    ) -> llm.ToolResult:
        added = []
        for text in args["items"]:
            if text.strip():
                item = manual_item(text)
                data.shopping.async_add(item)
                added.append(item.summary)
        return _ok({"added": added})


class GetPantryTool(_GustlTool):
    """What is at home."""

    name = f"{DOMAIN}__get_pantry"
    title = "Get pantry"
    description = (
        "List the food in the Gustl pantry with best-before dates; items that "
        "expire soon are marked."
    )
    parameters = probatio.Schema({})
    annotations = _READ_ONLY

    @override
    async def _async_run(
        self,
        hass: HomeAssistant,
        data: GustlData,
        args: dict[str, Any],
        llm_context: llm.LLMContext,
    ) -> llm.ToolResult:
        today = dt_util.now().date()
        soon = {i.uid for i in data.pantry.expiring(today, data.settings.expiry_days)}
        return _ok(
            {
                "items": [
                    {
                        "item": item.summary,
                        "best_before": item.due.isoformat() if item.due else None,
                        "expires_soon": item.uid in soon,
                    }
                    for item in data.pantry.open_items()
                ]
            }
        )


class AddToPantryTool(_GustlTool):
    """Add food to the pantry."""

    name = f"{DOMAIN}__add_to_pantry"
    title = "Add to pantry"
    description = (
        "Add food that is at home to the Gustl pantry, optionally with its "
        "best-before date."
    )
    parameters = probatio.Schema(
        {
            probatio.Required("items"): _STR_LIST,
            probatio.Optional("best_before", description="YYYY-MM-DD"): cv.date,
        }
    )
    annotations = _WRITE

    @override
    async def _async_run(
        self,
        hass: HomeAssistant,
        data: GustlData,
        args: dict[str, Any],
        llm_context: llm.LLMContext,
    ) -> llm.ToolResult:
        added = []
        for text in args["items"]:
            if text.strip():
                item = manual_item(text)
                item.due = args.get("best_before")
                data.pantry.async_add(item)
                added.append(item.summary)
        return _ok({"added": added})


class CookingTool(_GustlTool):
    """Step-by-step cooking."""

    name = f"{DOMAIN}__cooking"
    title = "Cooking mode"
    description = (
        "Guide the user through a recipe step by step. Actions: start (a recipe "
        "by name, or the next planned meal), status (current step and "
        "ingredients), next, previous, repeat, goto (step number), timer (start "
        "a timer for the current step), finish. Read the step text to the user."
    )
    parameters = probatio.Schema(
        {
            probatio.Required("action"): probatio.In(
                [
                    "start",
                    "status",
                    "next",
                    "previous",
                    "repeat",
                    "goto",
                    "timer",
                    "finish",
                ]
            ),
            probatio.Optional("recipe", description="Recipe name or id"): cv.string,
            probatio.Optional("servings"): probatio.All(
                probatio.Coerce(float), probatio.Range(min=0.25, max=100)
            ),
            probatio.Optional("step"): probatio.All(
                probatio.Coerce(int), probatio.Range(min=1)
            ),
        }
    )
    annotations = _WRITE

    @override
    async def _async_run(
        self,
        hass: HomeAssistant,
        data: GustlData,
        args: dict[str, Any],
        llm_context: llm.LLMContext,
    ) -> llm.ToolResult:
        action = args["action"]
        context = llm_context.context
        if action == "start":
            service_data: dict[str, Any] = {}
            if "recipe" in args:
                recipe, suggestions = resolve_recipe(data, args["recipe"])
                if recipe is None:
                    return _error("Recipe not found", similar=suggestions)
                service_data["recipe_id"] = recipe.id
            if "servings" in args:
                service_data["servings"] = args["servings"]
            await self._service(
                hass, GustlService.START_COOKING, service_data, llm_context
            )
        elif action in ("next", "previous"):
            await data.cooking.async_move(1 if action == "next" else -1, context)
        elif action == "goto":
            if "step" not in args:
                return _error("Give the step number")
            await data.cooking.async_goto(args["step"] - 1, context)
        elif action == "timer":
            await data.cooking.async_start_timer()
        elif action == "finish":
            await data.cooking.async_finish(context=context)
            return _ok({"finished": True})
        state = data.cooking.as_dict()
        if not state["active"]:
            return _error("Nothing is being cooked")
        step = state["steps"][state["step"] - 1]
        result: dict[str, Any] = {
            "recipe": state["recipe"],
            "step": state["step"],
            "total_steps": state["total_steps"],
            "text": step["text"],
            "timer_minutes": round(step["duration_s"] / 60, 1)
            if step["duration_s"]
            else None,
            "oven_c": step["temperature_c"],
        }
        if action in ("start", "status"):
            result["servings"] = state["servings"]
            result["ingredients"] = state["ingredients"]
        if action == "timer":
            result["timer_started"] = True
        return _ok(result)


TOOLS: tuple[type[_GustlTool], ...] = (
    SearchRecipesTool,
    GetRecipeTool,
    SuggestMealTool,
    GetMealPlanTool,
    SetMealTool,
    PlanMealsTool,
    AddToShoppingListTool,
    GetPantryTool,
    AddToPantryTool,
    CookingTool,
)


@callback
def async_get_tools(
    hass: HomeAssistant, llm_context: llm.LLMContext, api_id: str
) -> LLMTools | None:
    """Return the Gustl tools for the Assist API."""
    if api_id != llm.LLM_API_ASSIST:
        return None
    if (
        entry := _loaded_entry(hass)
    ) is None or not entry.runtime_data.settings.llm_tools:
        return None
    now = dt_util.now()
    prompt = (
        "Gustl manages the household's recipes, meal plan and shopping list; use the "
        f"{DOMAIN}__ tools for questions about meals, cooking and groceries. "
        f"Today is {now.strftime('%A')}, {now.date().isoformat()}."
    )
    return LLMTools(tools=[tool() for tool in TOOLS], prompt=prompt)
