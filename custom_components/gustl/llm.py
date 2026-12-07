"""Gustl tools for voice assistants (Assist API).

The tools call the Gustl actions where possible, so validation, events and
behavior are the same as in automations.
"""

from __future__ import annotations

from datetime import date, timedelta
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
from .recipes.ingredients import format_ingredient
from .recipes.scaling import scale_ingredients
from .services import GustlService
from .shopping import STAPLES, manual_item
from .suggest import available_foods, missing_foods, same_food, suggest_recipes

_READ_ONLY = llm.ToolAnnotations(
    read_only=True, destructive=False, idempotent=True, open_world=False
)
_WRITE = llm.ToolAnnotations(
    read_only=False, destructive=False, idempotent=False, open_world=False
)
_SLOTS = [s.value for s in Slot]
_STR_LIST = probatio.All(cv.ensure_list, [cv.string])
_SERVINGS = probatio.All(probatio.Coerce(float), probatio.Range(min=0.25, max=100))
# English names, independent of the system locale.
_WEEKDAYS = (
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
)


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


def missing_for_recipe(
    data: GustlData, recipe: Recipe, servings: float
) -> tuple[list[str], list[str]]:
    """Return the ingredients to buy for a recipe and those already on the list.

    What is in the pantry, staples and optional ingredients are left out.
    """
    missing = set(missing_foods(recipe, available_foods(data, None)))
    listed_keys = {i.food_key for i in data.shopping.open_items() if i.food_key}
    to_buy: list[str] = []
    on_list: list[str] = []
    for line in scale_ingredients(recipe, servings):
        if (
            not line.food_key
            or line.optional
            or line.food_key in STAPLES
            or line.food not in missing
        ):
            continue
        text = format_ingredient(line, data.settings.language, with_note=False)
        if any(same_food(line.food_key, key) for key in listed_keys):
            on_list.append(text)
        else:
            to_buy.append(text)
    return to_buy, on_list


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
            probatio.Optional("servings"): _SERVINGS,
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
        "days), e.g. for 'What is for dinner today?' or 'What do we eat on "
        "Friday?'. For a single day give the same start_date and end_date; give "
        "slot to ask for one meal only."
    )
    parameters = probatio.Schema(
        {
            probatio.Optional("start_date", description="YYYY-MM-DD"): cv.date,
            probatio.Optional("end_date", description="YYYY-MM-DD"): cv.date,
            probatio.Optional("slot"): probatio.In(_SLOTS),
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
        slot = args.pop("slot", None)
        response = await self._service(
            hass, GustlService.GET_MEAL_PLAN, args, llm_context
        )
        meals = [
            {
                "date": meal["day"],
                "weekday": _WEEKDAYS[cv.date(meal["day"]).weekday()],
                "slot": meal["slot"],
                "title": meal["title"],
                "leftovers": bool(meal.get("leftovers_from")),
                "status": meal["status"],
            }
            for meal in response.get("meals", [])
            if isinstance(meal, dict) and slot in (None, meal["slot"])
        ]
        return _ok({**response, "meals": meals})


class SetMealTool(_GustlTool):
    """Put a meal into the plan."""

    name = f"{DOMAIN}__set_meal"
    title = "Set meal"
    description = (
        "Plan a meal for a day: a recipe from the collection (name or id) or a free "
        "title. A free title does not create a recipe: to save a new dish, call "
        f"{DOMAIN}__create_recipe first. Replaces the meal in that slot. Set "
        "leftovers to eat leftovers of an earlier meal with the same recipe."
    )
    parameters = probatio.Schema(
        {
            probatio.Required("date", description="YYYY-MM-DD"): cv.date,
            probatio.Optional("slot"): probatio.In(_SLOTS),
            probatio.Optional("recipe", description="Recipe name or id"): cv.string,
            probatio.Optional("title", description="Free text meal"): cv.string,
            probatio.Optional("servings"): _SERVINGS,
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
        "used, e.g. for 'What can I cook today?'. Returns the best matches with "
        "used and missing ingredients."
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
        wanted = available_foods(data, args.get("ingredients"))
        return _ok(
            {"suggestions": suggest_recipes(data, wanted, args.get("max_minutes"))}
        )


class AddToShoppingListTool(_GustlTool):
    """Add items or the missing ingredients of a recipe to the shopping list."""

    name = f"{DOMAIN}__add_to_shopping_list"
    title = "Add to shopping list"
    description = (
        "Add items to the Gustl shopping list, one entry per item, with an amount "
        'if known, e.g. "2 l Milch". Give recipe to add the ingredients of a '
        "recipe that are not at home and not yet on the list."
    )
    parameters = probatio.Schema(
        {
            probatio.Optional("items"): _STR_LIST,
            probatio.Optional("recipe", description="Recipe name or id"): cv.string,
            probatio.Optional("servings"): _SERVINGS,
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
        if "items" not in args and "recipe" not in args:
            return _error("Give items or a recipe")
        added: list[str] = []
        result: dict[str, Any] = {}
        for text in args.get("items", []):
            if text.strip():
                item = manual_item(text)
                data.shopping.async_add(item)
                added.append(item.summary)
        if "recipe" in args:
            recipe, suggestions = resolve_recipe(data, args["recipe"])
            if recipe is None:
                return _error("Recipe not found", similar=suggestions, added=added)
            servings = args.get("servings") or data.settings.household_size
            to_buy, on_list = missing_for_recipe(data, recipe, servings)
            for text in to_buy:
                item = manual_item(text)
                item.sources = [recipe.name]
                data.shopping.async_add(item)
                added.append(item.summary)
            result = {"recipe": recipe.name, "already_on_list": on_list}
        return _ok({"added": added, **result})


class GetShoppingListTool(_GustlTool):
    """What is on the shopping list."""

    name = f"{DOMAIN}__get_shopping_list"
    title = "Get shopping list"
    description = (
        "List the open items of the Gustl shopping list, e.g. for 'What do I "
        "need to buy?'."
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
        items = [item.summary for item in data.shopping.open_items()]
        return _ok({"count": len(items), "items": items})


class MissingIngredientsTool(_GustlTool):
    """What is missing for a recipe."""

    name = f"{DOMAIN}__missing_ingredients"
    title = "Missing ingredients"
    description = (
        "Check which ingredients of a recipe are not in the Gustl pantry, e.g. "
        "for 'What do I need for lasagne?'. Staples like salt are left out; "
        "ingredients already on the shopping list are listed separately. Offer "
        f"to add the missing ones with {DOMAIN}__add_to_shopping_list."
    )
    parameters = probatio.Schema(
        {
            probatio.Required("recipe", description="Recipe name or id"): cv.string,
            probatio.Optional("servings"): _SERVINGS,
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
        servings = args.get("servings") or data.settings.household_size
        to_buy, on_list = missing_for_recipe(data, recipe, servings)
        return _ok(
            {
                "recipe": recipe.name,
                "servings": servings,
                "missing": to_buy,
                "already_on_shopping_list": on_list,
                # Without a pantry Gustl cannot know what is at home.
                "pantry_empty": not data.pantry.open_items(),
            }
        )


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
        "Guide the user through a recipe step by step, e.g. 'Start cooking "
        "lasagne', 'Next step', 'What was that again?'. Actions: start (a recipe "
        "by name, or the next planned meal), status (current step and "
        "ingredients), next, previous, repeat, goto (step number), timer (start "
        "a timer for the current step), finish (the dish was cooked), cancel "
        "(stop without marking it cooked). Read the step text to the user as it "
        "is; on the last step, offer to finish."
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
                    "cancel",
                ]
            ),
            probatio.Optional("recipe", description="Recipe name or id"): cv.string,
            probatio.Optional("servings"): _SERVINGS,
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
        before = data.cooking.as_dict().get("step")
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
        elif action in ("finish", "cancel"):
            await data.cooking.async_finish(cooked=action == "finish", context=context)
            return _ok({"finished": True, "cooked": action == "finish"})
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
            "last_step": state["step"] == state["total_steps"],
        }
        if action in ("next", "previous") and state["step"] == before:
            # Already at the first or last step: nothing to move to.
            result["no_more_steps"] = True
        if action in ("start", "status"):
            result["servings"] = state["servings"]
            result["ingredients"] = state["ingredients"]
        if action == "timer":
            result["timer_started"] = True
        return _ok(result)


class CreateRecipeTool(_GustlTool):
    """Save a new recipe in the collection."""

    name = f"{DOMAIN}__create_recipe"
    title = "Create recipe"
    description = (
        "Save a new recipe in the household's recipe collection, e.g. when the user "
        "asks to add, save or remember a dish. Give ingredient lines with quantity "
        "and unit (e.g. '200 g Nudeln') and the steps. To plan it afterwards, call "
        f"{DOMAIN}__set_meal with its name."
    )
    parameters = probatio.Schema(
        {
            probatio.Required("name"): cv.string,
            probatio.Required(
                "ingredients", description="One line per ingredient, e.g. 200 g Mehl"
            ): _STR_LIST,
            probatio.Optional("steps", default=list): _STR_LIST,
            probatio.Optional("servings"): _SERVINGS,
            probatio.Optional("total_minutes"): probatio.All(
                probatio.Coerce(int), probatio.Range(min=1, max=24 * 60)
            ),
            probatio.Optional("description"): cv.string,
            probatio.Optional("tags"): _STR_LIST,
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
        name: str = args["name"].strip()
        for recipe in data.recipes.recipes:
            if recipe.name.casefold() == name.casefold():
                return _ok(
                    {"recipe": recipe.name, "recipe_id": recipe.id, "created": False}
                )
        response = await self._service(
            hass, GustlService.CREATE_RECIPE, {**args, "name": name}, llm_context
        )
        recipe_data: dict[str, Any] = dict(response["recipe"])
        return _ok(
            {
                "recipe": recipe_data["name"],
                "recipe_id": recipe_data["id"],
                "created": True,
            }
        )


class ImportRecipeTool(_GustlTool):
    """Import a recipe from a web page."""

    name = f"{DOMAIN}__import_recipe"
    title = "Import recipe"
    description = (
        "Save a recipe from a web page (URL) in the recipe collection. Use "
        f"{DOMAIN}__create_recipe instead when there is no URL."
    )
    parameters = probatio.Schema({probatio.Required("url"): cv.url})
    annotations = llm.ToolAnnotations(
        read_only=False, destructive=False, idempotent=True, open_world=True
    )

    @override
    async def _async_run(
        self,
        hass: HomeAssistant,
        data: GustlData,
        args: dict[str, Any],
        llm_context: llm.LLMContext,
    ) -> llm.ToolResult:
        response = await self._service(
            hass, GustlService.IMPORT_RECIPE, {"url": args["url"]}, llm_context
        )
        recipe_data: dict[str, Any] = dict(response["recipe"])
        return _ok(
            {
                "recipe": recipe_data["name"],
                "recipe_id": recipe_data["id"],
                "created": bool(response.get("created")),
            }
        )


TOOLS: tuple[type[_GustlTool], ...] = (
    SearchRecipesTool,
    GetRecipeTool,
    CreateRecipeTool,
    ImportRecipeTool,
    SuggestMealTool,
    GetMealPlanTool,
    SetMealTool,
    PlanMealsTool,
    AddToShoppingListTool,
    GetShoppingListTool,
    MissingIngredientsTool,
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
    prompt = build_prompt(entry.runtime_data, dt_util.now().date())
    return LLMTools(tools=[tool() for tool in TOOLS], prompt=prompt)


def build_prompt(data: GustlData, today: date) -> str:
    """Return the Gustl part of the system prompt.

    The dates of the coming week are spelled out, so that the model does not
    have to calculate "tomorrow" or "Friday" itself.
    """
    days = "; ".join(
        f"{_WEEKDAYS[day.weekday()]} {day.isoformat()}"
        for day in (today + timedelta(days=n) for n in range(1, 7))
    )
    slots = ", ".join(s.value for s in data.settings.slots)
    return "\n".join(
        (
            (
                "Gustl manages the household's recipes, meal plan, pantry and shopping "
                f"list; use the {DOMAIN}__ tools for questions about meals, cooking "
                "and groceries. When the user wants a dish saved or added as a recipe, "
                f"create the recipe with {DOMAIN}__create_recipe (or "
                f"{DOMAIN}__import_recipe for a link)."
            ),
            (
                f"Today is {_WEEKDAYS[today.weekday()]}, {today.isoformat()}. "
                f"Tomorrow is {(today + timedelta(days=1)).isoformat()}. Next days: "
                f"{days}. A weekday name means the next such day from this list."
            ),
            (
                f"Meals of the day in the plan: {slots}. Breakfast is Frühstück, "
                "lunch is Mittagessen, dinner is Abendessen. 'What can I cook "
                f"today?': look at today's plan with {DOMAIN}__get_meal_plan first; "
                f"if nothing is planned, use {DOMAIN}__suggest_meal."
            ),
            (
                "Answers are usually spoken: reply in one to three short sentences of "
                "plain text, without markdown, lists, ids or links. Name at most three "
                "dishes or items and say how many more there are. Say amounts and "
                "dates the way people speak (e.g. 'Friday' instead of a date). In "
                "cooking mode, read only the current step."
            ),
        )
    )
