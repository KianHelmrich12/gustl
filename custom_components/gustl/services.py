"""Actions of Gustl."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from datetime import date, timedelta
from enum import StrEnum
from pathlib import Path
from typing import Any, cast

import probatio

from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv, selector
from homeassistant.util import dt as dt_util

from .ai import async_ai_available, async_extract_recipe
from .const import (
    DOMAIN,
    EVENT_PLAN_UPDATED,
    EVENT_SHOPPING_LIST_GENERATED,
    LOGGER,
    Slot,
)
from .data import GustlConfigEntry, GustlData
from .fetch import FetchError, async_fetch_page
from .models import MealPlanEntry, Recipe, Source, new_id
from .pantry import apply as apply_pantry, consume
from .planning import async_plan, next_meal
from .recipes.exports import ExportError, read_export
from .recipes.ingredients import format_ingredient
from .recipes.jsonld import (
    NoRecipeFoundError,
    ingredient_lines,
    make_step,
    page_text,
    parse_recipe_html,
)
from .recipes.plain import recipe_from_plain_text
from .recipes.scaling import scale_ingredients
from .shopping import STAPLES, build_shopping_items, manual_item, merge_generated
from .storage import NotFoundError
from .suggest import (
    async_meal_ideas,
    available_foods,
    missing_foods,
    suggest_recipes,
)


class GustlService(StrEnum):
    """Actions of Gustl."""

    IMPORT_RECIPE = "import_recipe"
    CREATE_RECIPE = "create_recipe"
    UPDATE_RECIPE = "update_recipe"
    DELETE_RECIPE = "delete_recipe"
    GET_RECIPE = "get_recipe"
    SEARCH_RECIPES = "search_recipes"
    SET_MEAL = "set_meal"
    CLEAR_MEAL = "clear_meal"
    GET_MEAL_PLAN = "get_meal_plan"
    GENERATE_SHOPPING_LIST = "generate_shopping_list"
    GENERATE_PLAN = "generate_plan"
    START_COOKING = "start_cooking"
    COOKING_STEP = "cooking_step"
    START_COOKING_TIMER = "start_cooking_timer"
    FINISH_COOKING = "finish_cooking"
    CONSUME_PANTRY = "consume_pantry"
    IMPORT_FILE = "import_file"
    SUGGEST_MEALS = "suggest_meals"
    ADD_TO_SHOPPING_LIST = "add_to_shopping_list"


class Arg(StrEnum):
    """Action arguments."""

    URL = "url"
    UPDATE_EXISTING = "update_existing"
    RECIPE_ID = "recipe_id"
    NAME = "name"
    DESCRIPTION = "description"
    SERVINGS = "servings"
    INGREDIENTS = "ingredients"
    STEPS = "steps"
    TAGS = "tags"
    PREP_MINUTES = "prep_minutes"
    COOK_MINUTES = "cook_minutes"
    TOTAL_MINUTES = "total_minutes"
    SOURCE_URL = "source_url"
    NOTES = "notes"
    QUERY = "query"
    MAX_MINUTES = "max_minutes"
    LIMIT = "limit"
    DATE = "date"
    SLOT = "slot"
    TITLE = "title"
    NOTE = "note"
    COOK_DOUBLE = "cook_double"
    LEFTOVERS = "leftovers"
    START_DATE = "start_date"
    END_DATE = "end_date"
    TEXT = "text"
    IMAGE = "image"
    DAYS = "days"
    SLOTS = "slots"
    WISHES = "wishes"
    OVERWRITE = "overwrite"
    DRY_RUN = "dry_run"
    USE_AI = "use_ai"
    ACTION = "action"
    STEP = "step"
    COOKED = "cooked"
    PATH = "path"
    IDEAS = "ideas"
    ITEMS = "items"
    ONLY_MISSING = "only_missing"


_POSITIVE = probatio.All(probatio.Coerce(float), probatio.Range(min=0.25, max=100))
_MINUTES = probatio.All(probatio.Coerce(int), probatio.Range(min=0, max=10080))
_STR_LIST = probatio.All(cv.ensure_list, [cv.string])

_RECIPE_FIELDS: dict[Any, Any] = {
    probatio.Optional(Arg.DESCRIPTION): cv.string,
    probatio.Optional(Arg.SERVINGS): _POSITIVE,
    probatio.Optional(Arg.INGREDIENTS): _STR_LIST,
    probatio.Optional(Arg.STEPS): _STR_LIST,
    probatio.Optional(Arg.TAGS): _STR_LIST,
    probatio.Optional(Arg.PREP_MINUTES): _MINUTES,
    probatio.Optional(Arg.COOK_MINUTES): _MINUTES,
    probatio.Optional(Arg.TOTAL_MINUTES): _MINUTES,
    probatio.Optional(Arg.SOURCE_URL): cv.url,
    probatio.Optional(Arg.NOTES): cv.string,
}

SCHEMAS: dict[GustlService, probatio.Schema] = {
    GustlService.IMPORT_RECIPE: probatio.Schema(
        {
            probatio.Optional(Arg.URL): cv.url,
            probatio.Optional(Arg.TEXT): cv.string,
            probatio.Optional(Arg.IMAGE): selector.MediaSelector(
                {"accept": ["image/*"]}
            ),
            probatio.Optional(Arg.UPDATE_EXISTING, default=False): cv.boolean,
        }
    ),
    GustlService.CREATE_RECIPE: probatio.Schema(
        {probatio.Required(Arg.NAME): cv.string, **_RECIPE_FIELDS}
    ),
    GustlService.UPDATE_RECIPE: probatio.Schema(
        {
            probatio.Required(Arg.RECIPE_ID): cv.string,
            probatio.Optional(Arg.NAME): cv.string,
            **_RECIPE_FIELDS,
        }
    ),
    GustlService.DELETE_RECIPE: probatio.Schema(
        {probatio.Required(Arg.RECIPE_ID): cv.string}
    ),
    GustlService.GET_RECIPE: probatio.Schema(
        {
            probatio.Required(Arg.RECIPE_ID): cv.string,
            probatio.Optional(Arg.SERVINGS): _POSITIVE,
        }
    ),
    GustlService.SEARCH_RECIPES: probatio.Schema(
        {
            probatio.Optional(Arg.QUERY): cv.string,
            probatio.Optional(Arg.INGREDIENTS, default=[]): _STR_LIST,
            probatio.Optional(Arg.TAGS, default=[]): _STR_LIST,
            probatio.Optional(Arg.MAX_MINUTES): _MINUTES,
            probatio.Optional(Arg.LIMIT, default=20): probatio.All(
                probatio.Coerce(int), probatio.Range(min=1, max=200)
            ),
        }
    ),
    GustlService.SET_MEAL: probatio.Schema(
        {
            probatio.Required(Arg.DATE): cv.date,
            probatio.Required(Arg.SLOT): probatio.In([s.value for s in Slot]),
            probatio.Optional(Arg.RECIPE_ID): cv.string,
            probatio.Optional(Arg.TITLE): cv.string,
            probatio.Optional(Arg.SERVINGS): _POSITIVE,
            probatio.Optional(Arg.NOTE): cv.string,
            probatio.Optional(Arg.COOK_DOUBLE, default=False): cv.boolean,
            probatio.Optional(Arg.LEFTOVERS, default=False): cv.boolean,
        }
    ),
    GustlService.CLEAR_MEAL: probatio.Schema(
        {
            probatio.Required(Arg.DATE): cv.date,
            probatio.Required(Arg.SLOT): probatio.In([s.value for s in Slot]),
        }
    ),
    GustlService.GET_MEAL_PLAN: probatio.Schema(
        {
            probatio.Optional(Arg.START_DATE): cv.date,
            probatio.Optional(Arg.END_DATE): cv.date,
        }
    ),
    GustlService.GENERATE_SHOPPING_LIST: probatio.Schema(
        {
            probatio.Optional(Arg.START_DATE): cv.date,
            probatio.Optional(Arg.END_DATE): cv.date,
        }
    ),
    GustlService.GENERATE_PLAN: probatio.Schema(
        {
            probatio.Optional(Arg.START_DATE): cv.date,
            probatio.Optional(Arg.DAYS, default=7): probatio.All(
                probatio.Coerce(int), probatio.Range(min=1, max=28)
            ),
            probatio.Optional(Arg.SLOTS): probatio.All(
                cv.ensure_list, [probatio.In([s.value for s in Slot])]
            ),
            probatio.Optional(Arg.WISHES): cv.string,
            probatio.Optional(Arg.OVERWRITE, default=False): cv.boolean,
            probatio.Optional(Arg.DRY_RUN, default=False): cv.boolean,
            probatio.Optional(Arg.USE_AI): cv.boolean,
        }
    ),
    GustlService.START_COOKING: probatio.Schema(
        {
            probatio.Optional(Arg.RECIPE_ID): cv.string,
            probatio.Optional(Arg.DATE): cv.date,
            probatio.Optional(Arg.SLOT): probatio.In([s.value for s in Slot]),
            probatio.Optional(Arg.SERVINGS): _POSITIVE,
        }
    ),
    GustlService.COOKING_STEP: probatio.Schema(
        {
            probatio.Optional(Arg.ACTION, default="next"): probatio.In(
                ["next", "previous", "first", "last"]
            ),
            probatio.Optional(Arg.STEP): probatio.All(
                probatio.Coerce(int), probatio.Range(min=1)
            ),
        }
    ),
    GustlService.START_COOKING_TIMER: probatio.Schema(
        {
            probatio.Optional(Arg.STEP): probatio.All(
                probatio.Coerce(int), probatio.Range(min=1)
            )
        }
    ),
    GustlService.SUGGEST_MEALS: probatio.Schema(
        {
            probatio.Optional(Arg.INGREDIENTS): _STR_LIST,
            probatio.Optional(Arg.WISHES): cv.string,
            probatio.Optional(Arg.MAX_MINUTES): _MINUTES,
            probatio.Optional(Arg.IDEAS, default=3): probatio.All(
                probatio.Coerce(int), probatio.Range(min=0, max=5)
            ),
            probatio.Optional(Arg.USE_AI): cv.boolean,
        }
    ),
    GustlService.ADD_TO_SHOPPING_LIST: probatio.Schema(
        {
            probatio.Optional(Arg.ITEMS): _STR_LIST,
            probatio.Optional(Arg.RECIPE_ID): cv.string,
            probatio.Optional(Arg.SERVINGS): _POSITIVE,
            probatio.Optional(Arg.ONLY_MISSING, default=True): cv.boolean,
            probatio.Optional(Arg.INGREDIENTS): _STR_LIST,
        }
    ),
    GustlService.IMPORT_FILE: probatio.Schema(
        {
            probatio.Required(Arg.PATH): cv.string,
            probatio.Optional(Arg.UPDATE_EXISTING, default=False): cv.boolean,
        }
    ),
    GustlService.CONSUME_PANTRY: probatio.Schema(
        {
            probatio.Required(Arg.RECIPE_ID): cv.string,
            probatio.Optional(Arg.SERVINGS): _POSITIVE,
            probatio.Optional(Arg.DRY_RUN, default=False): cv.boolean,
        }
    ),
    GustlService.FINISH_COOKING: probatio.Schema(
        {probatio.Optional(Arg.COOKED, default=True): cv.boolean}
    ),
}


def _entry(hass: HomeAssistant) -> GustlConfigEntry:
    entries: list[GustlConfigEntry] = hass.config_entries.async_loaded_entries(DOMAIN)
    if not entries:
        raise ServiceValidationError(
            translation_domain=DOMAIN, translation_key="not_loaded"
        )
    return entries[0]


def _recipe(data: GustlData, recipe_id: str) -> Recipe:
    try:
        return data.recipes.get(recipe_id)
    except NotFoundError as err:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="recipe_not_found",
            translation_placeholders={"recipe_id": recipe_id},
        ) from err


def _date_range(call: ServiceCall) -> tuple[date, date]:
    start: date = call.data.get(Arg.START_DATE) or dt_util.now().date()
    end: date = call.data.get(Arg.END_DATE) or start + timedelta(days=6)
    if end < start:
        raise ServiceValidationError(
            translation_domain=DOMAIN, translation_key="invalid_range"
        )
    return start, end


def _apply_fields(recipe: Recipe, data: dict[str, Any]) -> None:
    if Arg.NAME in data:
        recipe.name = data[Arg.NAME]
    if Arg.DESCRIPTION in data:
        recipe.description = data[Arg.DESCRIPTION] or None
    if Arg.SERVINGS in data:
        recipe.servings = data[Arg.SERVINGS]
    if Arg.INGREDIENTS in data:
        recipe.ingredients = ingredient_lines(data[Arg.INGREDIENTS])
    if Arg.STEPS in data:
        recipe.steps = [make_step(t.strip()) for t in data[Arg.STEPS] if t.strip()]
    if Arg.TAGS in data:
        recipe.tags = [t.strip() for t in data[Arg.TAGS] if t.strip()]
    for arg, attr in (
        (Arg.PREP_MINUTES, "prep_minutes"),
        (Arg.COOK_MINUTES, "cook_minutes"),
        (Arg.TOTAL_MINUTES, "total_minutes"),
    ):
        if arg in data:
            setattr(recipe, attr, data[arg] or None)
    if Arg.SOURCE_URL in data:
        recipe.source.url = data[Arg.SOURCE_URL]
    if Arg.NOTES in data:
        recipe.notes = data[Arg.NOTES] or None


def recipe_response(
    recipe: Recipe, data: GustlData, servings: float | None = None
) -> dict[str, Any]:
    """Return a recipe with display-ready (and optionally scaled) ingredients."""
    language = data.settings.language
    target = servings or recipe.servings
    lines = scale_ingredients(recipe, target)
    result = recipe.to_dict()
    result["servings_shown"] = target
    result["ingredients_text"] = [format_ingredient(line, language) for line in lines]
    result["ingredients"] = [line.to_dict() for line in lines]
    return result


def plan_response(entry: MealPlanEntry, data: GustlData) -> dict[str, Any]:
    """Return a plan entry with its recipe summary."""
    result = entry.to_dict()
    if entry.recipe_id:
        try:
            result["recipe"] = data.recipes.get(entry.recipe_id).to_summary()
        except NotFoundError:
            result["recipe"] = None
    return result


async def _recipe_from_url(
    hass: HomeAssistant, data: GustlData, url: str, call: ServiceCall
) -> Recipe:
    try:
        page = await async_fetch_page(hass, url)
    except FetchError as err:
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="fetch_failed",
            translation_placeholders={"url": url, "error": str(err)},
        ) from err
    try:
        return parse_recipe_html(page, url=url)
    except NoRecipeFoundError as err:
        if not async_ai_available(hass, data.settings):
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="no_recipe_found",
                translation_placeholders={"url": url},
            ) from err
    LOGGER.debug("No JSON-LD recipe on %s, asking AI", url)
    return await async_extract_recipe(
        hass, data.settings, text=page_text(page), url=url, context=call.context
    )


async def _import_recipe(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    data = _entry(hass).runtime_data
    url: str | None = call.data.get(Arg.URL)
    text: str | None = call.data.get(Arg.TEXT)
    image: dict[str, Any] | None = call.data.get(Arg.IMAGE)
    if not (url or text or image):
        raise ServiceValidationError(
            translation_domain=DOMAIN, translation_key="import_needs_source"
        )
    existing = data.recipes.find_by_source_url(url) if url else None
    if existing and not call.data[Arg.UPDATE_EXISTING]:
        return {"recipe": recipe_response(existing, data), "created": False}
    if url:
        recipe = await _recipe_from_url(hass, data, url, call)
    elif text and not image and not async_ai_available(hass, data.settings):
        # Without AI only a text with "Zutaten" and "Zubereitung" can be read.
        parsed = recipe_from_plain_text(text, servings=data.settings.household_size)
        if parsed is None:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="text_needs_ai"
            )
        recipe = parsed
    else:
        attachments = (
            [
                {
                    "media_content_id": image["media_content_id"],
                    "media_content_type": image["media_content_type"],
                }
            ]
            if image
            else None
        )
        recipe = await async_extract_recipe(
            hass,
            data.settings,
            text=text,
            attachments=attachments,
            context=call.context,
        )
    if existing:
        recipe.id = existing.id
        recipe.created_at = existing.created_at
        recipe.images = existing.images
        recipe.rating = existing.rating
        recipe.notes = existing.notes
    data.recipes.async_save(recipe)
    LOGGER.debug("Imported recipe %s (%s)", recipe.name, recipe.source.origin)
    return {"recipe": recipe_response(recipe, data), "created": existing is None}


async def _create_recipe(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    data = _entry(hass).runtime_data
    recipe = Recipe(
        name=call.data[Arg.NAME], servings=data.settings.household_size, source=Source()
    )
    _apply_fields(recipe, dict(call.data))
    data.recipes.async_save(recipe)
    return {"recipe": recipe_response(recipe, data)}


async def _update_recipe(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    data = _entry(hass).runtime_data
    recipe = _recipe(data, call.data[Arg.RECIPE_ID])
    _apply_fields(recipe, dict(call.data))
    data.recipes.async_save(recipe)
    return {"recipe": recipe_response(recipe, data)}


async def _delete_recipe(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    data = _entry(hass).runtime_data
    recipe = _recipe(data, call.data[Arg.RECIPE_ID])
    data.recipes.async_delete(recipe.id)
    data.plan.async_remove_recipe(recipe.id)
    return None


async def _get_recipe(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    data = _entry(hass).runtime_data
    recipe = _recipe(data, call.data[Arg.RECIPE_ID])
    return {"recipe": recipe_response(recipe, data, call.data.get(Arg.SERVINGS))}


async def _search_recipes(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    data = _entry(hass).runtime_data
    found = data.recipes.search(
        query=call.data.get(Arg.QUERY),
        ingredients=call.data[Arg.INGREDIENTS],
        tags=call.data[Arg.TAGS],
        max_minutes=call.data.get(Arg.MAX_MINUTES),
        limit=call.data[Arg.LIMIT],
    )
    return {"recipes": [r.to_summary() for r in found]}


async def _set_meal(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    data = _entry(hass).runtime_data
    day: date = call.data[Arg.DATE]
    slot: str = call.data[Arg.SLOT]
    recipe = (
        _recipe(data, call.data[Arg.RECIPE_ID]) if Arg.RECIPE_ID in call.data else None
    )
    title = call.data.get(Arg.TITLE) or (recipe.name if recipe else None)
    if not title:
        raise ServiceValidationError(
            translation_domain=DOMAIN, translation_key="meal_needs_recipe_or_title"
        )
    leftovers_from: str | None = None
    if call.data[Arg.LEFTOVERS]:
        # Leftovers of the latest earlier meal with the same recipe or title.
        earlier = [
            e
            for e in data.plan.between(day - timedelta(days=7), day)
            if (e.day, e.slot) < (day, slot)
            and ((recipe and e.recipe_id == recipe.id) or e.title == title)
        ]
        if not earlier:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="no_leftovers_source"
            )
        source = earlier[-1]
        source.cook_double = True
        data.plan.async_save(source)
        leftovers_from = source.uid
    existing = data.plan.find(day, slot)
    entry = MealPlanEntry(
        uid=existing.uid if existing else new_id(),
        day=day,
        slot=slot,
        title=title,
        recipe_id=recipe.id if recipe else None,
        servings=call.data.get(Arg.SERVINGS),
        note=call.data.get(Arg.NOTE),
        cook_double=call.data[Arg.COOK_DOUBLE],
        leftovers_from=leftovers_from,
    )
    data.plan.async_save(entry)
    hass.bus.async_fire(
        EVENT_PLAN_UPDATED, {"start_date": day.isoformat(), "end_date": day.isoformat()}
    )
    return {"meal": plan_response(entry, data)}


async def _clear_meal(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    data = _entry(hass).runtime_data
    day: date = call.data[Arg.DATE]
    if (entry := data.plan.find(day, call.data[Arg.SLOT])) is not None:
        data.plan.async_delete(entry.uid)
        hass.bus.async_fire(
            EVENT_PLAN_UPDATED,
            {"start_date": day.isoformat(), "end_date": day.isoformat()},
        )
    return None


async def _get_meal_plan(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    data = _entry(hass).runtime_data
    start, end = _date_range(call)
    return {
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "meals": [plan_response(e, data) for e in data.plan.between(start, end)],
    }


async def _generate_shopping_list(
    hass: HomeAssistant, call: ServiceCall
) -> ServiceResponse:
    data = _entry(hass).runtime_data
    start, end = _date_range(call)
    recipes = {r.id: r for r in data.recipes.recipes}
    generated = build_shopping_items(
        data.plan.between(start, end),
        recipes,
        default_servings=data.settings.household_size,
        language=data.settings.language,
        pantry=data.pantry.items,
    )
    data.shopping.async_replace(merge_generated(data.shopping.items, generated))
    hass.bus.async_fire(
        EVENT_SHOPPING_LIST_GENERATED,
        {
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
            "items": len(generated),
        },
    )
    return {"items": [i.to_dict() for i in generated]}


async def _generate_plan(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    data = _entry(hass).runtime_data
    start: date = call.data.get(Arg.START_DATE) or dt_util.now().date()
    slots = [Slot(s) for s in call.data[Arg.SLOTS]] if Arg.SLOTS in call.data else None
    result, entries = await async_plan(
        hass,
        data,
        start=start,
        days=call.data[Arg.DAYS],
        slots=slots,
        wishes=call.data.get(Arg.WISHES),
        overwrite=call.data[Arg.OVERWRITE],
        use_ai=call.data.get(Arg.USE_AI),
        context=call.context,
    )
    end = start + timedelta(days=call.data[Arg.DAYS] - 1)
    if not call.data[Arg.DRY_RUN]:
        for entry in entries:
            data.plan.async_save(entry)
        hass.bus.async_fire(
            EVENT_PLAN_UPDATED,
            {"start_date": start.isoformat(), "end_date": end.isoformat()},
        )
    return {
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "used_ai": result.used_ai,
        "saved": not call.data[Arg.DRY_RUN],
        "meals": [meal.to_dict() for meal in result.meals],
        "unfilled": [
            {"date": r.day.isoformat(), "slot": r.slot.value, "minutes": r.minutes}
            for r in result.unfilled
        ],
    }


async def _start_cooking(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    data = _entry(hass).runtime_data
    meal: MealPlanEntry | None = None
    if Arg.DATE in call.data:
        meal = data.plan.find(
            call.data[Arg.DATE], call.data.get(Arg.SLOT, data.settings.slots[-1])
        )
    elif Arg.RECIPE_ID not in call.data:
        found = next_meal(data, dt_util.now())
        meal = found[0] if found else None
    if Arg.RECIPE_ID in call.data:
        recipe = _recipe(data, call.data[Arg.RECIPE_ID])
    elif meal is not None and meal.recipe_id:
        recipe = _recipe(data, meal.recipe_id)
    else:
        raise ServiceValidationError(
            translation_domain=DOMAIN, translation_key="nothing_to_cook"
        )
    servings = call.data.get(Arg.SERVINGS)
    if servings is None and meal is not None and meal.recipe_id == recipe.id:
        servings = (meal.servings or data.settings.household_size) * (
            2 if meal.cook_double else 1
        )
    await data.cooking.async_start(
        recipe,
        servings=servings,
        meal_uid=meal.uid if meal and meal.recipe_id == recipe.id else None,
        context=call.context,
    )
    return {"cooking": data.cooking.as_dict()}


async def _cooking_step(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    cooking = _entry(hass).runtime_data.cooking
    if Arg.STEP in call.data:
        await cooking.async_goto(call.data[Arg.STEP] - 1, call.context)
    else:
        action = call.data[Arg.ACTION]
        if action in ("first", "last"):
            await cooking.async_goto(0 if action == "first" else 10_000, call.context)
        else:
            await cooking.async_move(1 if action == "next" else -1, call.context)
    return {"cooking": cooking.as_dict()}


async def _start_cooking_timer(
    hass: HomeAssistant, call: ServiceCall
) -> ServiceResponse:
    cooking = _entry(hass).runtime_data.cooking
    step = call.data.get(Arg.STEP)
    timer_id = await cooking.async_start_timer(None if step is None else step - 1)
    return {"timer_id": timer_id}


async def _suggest_meals(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    data = _entry(hass).runtime_data
    wanted = available_foods(data, call.data.get(Arg.INGREDIENTS))
    max_minutes = call.data.get(Arg.MAX_MINUTES)
    recipes = suggest_recipes(data, wanted, max_minutes)
    use_ai = call.data.get(Arg.USE_AI)
    ideas: list[dict[str, Any]] = []
    if call.data[Arg.IDEAS] and use_ai is not False:
        if async_ai_available(hass, data.settings):
            ideas = await async_meal_ideas(
                hass,
                data,
                wanted,
                count=call.data[Arg.IDEAS],
                wishes=call.data.get(Arg.WISHES),
                max_minutes=max_minutes,
                known=[r.name for r in data.recipes.recipes],
                context=call.context,
            )
        elif use_ai:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="ai_unavailable"
            )
    result: dict[str, Any] = {
        "available": sorted(set(wanted.values())),
        "recipes": recipes,
        "ideas": ideas,
    }
    return cast(ServiceResponse, result)


async def _add_to_shopping_list(
    hass: HomeAssistant, call: ServiceCall
) -> ServiceResponse:
    data = _entry(hass).runtime_data
    texts: list[tuple[str, str | None]] = [
        (text, None) for text in call.data.get(Arg.ITEMS, []) if text.strip()
    ]
    if recipe_id := call.data.get(Arg.RECIPE_ID):
        recipe = _recipe(data, recipe_id)
        servings = call.data.get(Arg.SERVINGS) or data.settings.household_size
        at_home = (
            available_foods(data, call.data.get(Arg.INGREDIENTS))
            if call.data[Arg.ONLY_MISSING]
            else {}
        )
        missing = set(missing_foods(recipe, at_home))
        texts.extend(
            (format_ingredient(line, data.settings.language), recipe.name)
            for line in scale_ingredients(recipe, servings)
            if line.food_key
            and not line.optional
            and line.food_key not in STAPLES
            and line.food in missing
        )
    if not texts:
        raise ServiceValidationError(
            translation_domain=DOMAIN, translation_key="nothing_to_add"
        )
    added: list[Any] = []
    for text, source in texts:
        item = manual_item(text)
        if source:
            item.sources = [source]
        data.shopping.async_add(item)
        added.append(item.summary)
    return {"added": added}


async def _import_file(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    data = _entry(hass).runtime_data
    raw: str = call.data[Arg.PATH]
    path = Path(raw) if Path(raw).is_absolute() else Path(hass.config.path(raw))
    if not hass.config.is_allowed_path(str(path)):
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="path_not_allowed",
            translation_placeholders={"path": raw},
        )
    try:
        recipes = await hass.async_add_executor_job(read_export, path)
    except (OSError, ExportError) as err:
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="import_file_failed",
            translation_placeholders={"path": raw, "error": str(err)},
        ) from err
    if not recipes:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="no_recipes_in_file",
            translation_placeholders={"path": raw},
        )
    created: list[Recipe] = []
    updated: list[Recipe] = []
    skipped: list[Any] = []
    for recipe in recipes:
        existing = (
            data.recipes.find_by_source_url(recipe.source.url)
            if recipe.source.url
            else None
        ) or data.recipes.find_by_name(recipe.name)
        if existing and not call.data[Arg.UPDATE_EXISTING]:
            skipped.append(recipe.name)
            continue
        if existing:
            recipe.id = existing.id
            recipe.created_at = existing.created_at
            recipe.rating = existing.rating
            updated.append(recipe)
        else:
            created.append(recipe)
        data.recipes.async_save(recipe)
    LOGGER.debug(
        "Imported %s: %d new, %d updated, %d skipped",
        raw,
        len(created),
        len(updated),
        len(skipped),
    )
    return {
        "created": [r.to_summary() for r in created],
        "updated": [r.to_summary() for r in updated],
        "skipped": skipped,
    }


async def _consume_pantry(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    data = _entry(hass).runtime_data
    recipe = _recipe(data, call.data[Arg.RECIPE_ID])
    servings = call.data.get(Arg.SERVINGS) or data.settings.household_size
    changes = consume(
        scale_ingredients(recipe, servings),
        data.pantry.items,
        data.settings.language,
    )
    if not call.data[Arg.DRY_RUN]:
        apply_pantry(data.pantry, changes)
    return {"changes": [change.to_dict() for change in changes]}


async def _finish_cooking(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    cooking = _entry(hass).runtime_data.cooking
    await cooking.async_finish(cooked=call.data[Arg.COOKED], context=call.context)
    return None


_HANDLERS: dict[
    GustlService,
    tuple[
        Callable[[HomeAssistant, ServiceCall], Awaitable[ServiceResponse]],
        SupportsResponse,
    ],
] = {
    GustlService.IMPORT_RECIPE: (_import_recipe, SupportsResponse.OPTIONAL),
    GustlService.CREATE_RECIPE: (_create_recipe, SupportsResponse.OPTIONAL),
    GustlService.UPDATE_RECIPE: (_update_recipe, SupportsResponse.OPTIONAL),
    GustlService.DELETE_RECIPE: (_delete_recipe, SupportsResponse.NONE),
    GustlService.GET_RECIPE: (_get_recipe, SupportsResponse.ONLY),
    GustlService.SEARCH_RECIPES: (_search_recipes, SupportsResponse.ONLY),
    GustlService.SET_MEAL: (_set_meal, SupportsResponse.OPTIONAL),
    GustlService.CLEAR_MEAL: (_clear_meal, SupportsResponse.NONE),
    GustlService.GET_MEAL_PLAN: (_get_meal_plan, SupportsResponse.ONLY),
    GustlService.GENERATE_SHOPPING_LIST: (
        _generate_shopping_list,
        SupportsResponse.OPTIONAL,
    ),
    GustlService.GENERATE_PLAN: (_generate_plan, SupportsResponse.OPTIONAL),
    GustlService.START_COOKING: (_start_cooking, SupportsResponse.OPTIONAL),
    GustlService.COOKING_STEP: (_cooking_step, SupportsResponse.OPTIONAL),
    GustlService.START_COOKING_TIMER: (
        _start_cooking_timer,
        SupportsResponse.OPTIONAL,
    ),
    GustlService.FINISH_COOKING: (_finish_cooking, SupportsResponse.NONE),
    GustlService.CONSUME_PANTRY: (_consume_pantry, SupportsResponse.OPTIONAL),
    GustlService.IMPORT_FILE: (_import_file, SupportsResponse.OPTIONAL),
    GustlService.SUGGEST_MEALS: (_suggest_meals, SupportsResponse.ONLY),
    GustlService.ADD_TO_SHOPPING_LIST: (
        _add_to_shopping_list,
        SupportsResponse.OPTIONAL,
    ),
}


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Register the Gustl actions."""
    for service, (handler, supports_response) in _HANDLERS.items():

        async def _handle(
            call: ServiceCall,
            handler: Callable[
                [HomeAssistant, ServiceCall], Awaitable[ServiceResponse]
            ] = handler,
        ) -> ServiceResponse:
            return await handler(hass, call)

        hass.services.async_register(
            DOMAIN,
            service,
            _handle,
            schema=SCHEMAS[service],
            supports_response=supports_response,
        )
