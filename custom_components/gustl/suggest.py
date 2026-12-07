"""What can I cook? Suggestions from the recipe collection and ideas from AI."""

from __future__ import annotations

from typing import Any

import probatio

from homeassistant.core import Context, HomeAssistant

from .ai import LANGUAGE_NAMES, async_generate, recipe_from_ai
from .data import GustlData
from .models import ImportOrigin, Recipe
from .recipes.diet import fits_diet, matches_any
from .recipes.ingredients import food_key
from .shopping import STAPLES

IDEAS_STRUCTURE = probatio.Schema(
    {
        probatio.Required("ideas", description="Recipe ideas"): [
            {
                probatio.Required("name", description="Title of the dish"): str,
                probatio.Optional(
                    "description", description="One sentence why it fits"
                ): str,
                probatio.Optional("servings"): float,
                probatio.Optional("total_minutes"): int,
                probatio.Required(
                    "ingredients",
                    description='One ingredient per entry, e.g. "200 g Reis"',
                ): [str],
                probatio.Required("steps", description="One step per entry"): [str],
                probatio.Optional("tags"): [str],
            }
        ]
    }
)


def available_foods(data: GustlData, ingredients: list[str] | None) -> dict[str, str]:
    """Return the foods at hand (food key → name): given ones or the pantry."""
    if ingredients:
        return {key: name for name in ingredients if (key := food_key(name))}
    return {
        item.food_key: item.summary
        for item in data.pantry.open_items()
        if item.food_key
    }


def same_food(first: str, second: str) -> bool:
    """Return whether two food keys name the same food.

    Every word of the shorter key must be a word of the other one or the
    start of a compound there: "linse" is "rote_linse", "knoblauch" is
    "knoblauchzeh", but "milch" is not "kokosmilch".
    """
    short, long = sorted(
        (first.split("_"), second.split("_")), key=lambda w: (len(w), len("".join(w)))
    )
    return all(
        any(w == s or (len(s) >= 3 and w.startswith(s)) for w in long) for s in short
    )


def _matches(key: str, wanted: dict[str, str] | set[str]) -> bool:
    return any(same_food(key, w) for w in wanted)


def missing_foods(recipe: Recipe, wanted: dict[str, str]) -> list[str]:
    """Return the ingredients of a recipe that are not at hand (no staples)."""
    return [
        line.food
        for line in recipe.ingredients
        if line.food_key
        and not line.optional
        and line.food_key not in STAPLES
        and not _matches(line.food_key, wanted)
    ]


def _allowed(data: GustlData, recipe: Recipe) -> bool:
    settings = data.settings
    return fits_diet(recipe, settings.diet) and not matches_any(
        recipe, settings.exclusions
    )


def suggest_recipes(
    data: GustlData, wanted: dict[str, str], max_minutes: int | None, limit: int = 5
) -> list[dict[str, Any]]:
    """Rank recipes by how many of the wanted foods (key → name) they use."""
    if not wanted:
        return []
    ranked: list[tuple[float, Recipe, list[str], list[str]]] = []
    for recipe in data.recipes.recipes:
        if not _allowed(data, recipe):
            continue
        duration = recipe.duration_minutes
        if max_minutes is not None and duration is not None and duration > max_minutes:
            continue
        keys = [line.food_key for line in recipe.ingredients if line.food_key]
        used = [
            name for key, name in wanted.items() if any(same_food(key, k) for k in keys)
        ]
        if not used:
            continue
        missing = missing_foods(recipe, wanted)
        score = len(used) / len(wanted) + len(used) / max(len(keys), 1)
        ranked.append((score, recipe, used, missing))
    ranked.sort(key=lambda item: (-item[0], len(item[3]), item[1].name))
    return [
        {
            "recipe": recipe.name,
            "recipe_id": recipe.id,
            "total_minutes": recipe.duration_minutes,
            "image_url": recipe.image_url,
            "uses": used,
            "missing": missing[:10],
        }
        for _, recipe, used, missing in ranked[:limit]
    ]


def idea_instructions(
    data: GustlData,
    wanted: dict[str, str],
    *,
    count: int,
    wishes: str | None,
    max_minutes: int | None,
    known: list[str],
) -> str:
    """Return the AI instructions for recipe ideas.

    Exclusions and dislikes are not sent; ideas that contain them are dropped
    afterwards, as for planning.
    """
    settings = data.settings
    language = LANGUAGE_NAMES.get(settings.language, settings.language)
    lines = [
        (
            f"Suggest {count} home-cooking recipes for {settings.household_size:g} "
            "people that use as much as possible of the food at hand. Basic staples "
            "(salt, pepper, oil, water, common spices) may be assumed. Keep the "
            "list of other missing ingredients short. Use metric units. "
            f"Write everything in {language}."
        ),
        f"Diet: {settings.diet.value}.",
    ]
    if wanted:
        lines.append("Food at hand: " + ", ".join(sorted(set(wanted.values()))) + ".")
    if max_minutes:
        lines.append(f"Each recipe must take at most {max_minutes} minutes in total.")
    if known:
        lines.append(
            "Do not suggest these dishes, the household already has them: "
            + ", ".join(known[:30])
            + "."
        )
    if wishes:
        lines.append(f"Wishes of the household: {wishes}")
    return "\n".join(lines)


async def async_meal_ideas(
    hass: HomeAssistant,
    data: GustlData,
    wanted: dict[str, str],
    *,
    count: int = 3,
    wishes: str | None = None,
    max_minutes: int | None = None,
    known: list[str] | None = None,
    context: Context | None = None,
) -> list[dict[str, Any]]:
    """Ask AI Task for new recipe ideas and check them."""
    answer = await async_generate(
        hass,
        data.settings,
        task_name="Gustl: meal ideas",
        instructions=idea_instructions(
            data,
            wanted,
            count=count,
            wishes=wishes,
            max_minutes=max_minutes,
            known=known or [],
        ),
        structure=IDEAS_STRUCTURE,
        context=context,
    )
    ideas: list[dict[str, Any]] = []
    raw = answer.get("ideas")
    for item in raw if isinstance(raw, list) else []:
        if not isinstance(item, dict):
            continue
        recipe = recipe_from_ai(
            {"is_recipe": True, **item},
            origin=ImportOrigin.AI,
            url=None,
            servings=data.settings.household_size,
        )
        if recipe is None or not _allowed(data, recipe):
            continue
        if matches_any(recipe, data.settings.dislikes):
            continue
        ideas.append(
            {
                "name": recipe.name,
                "description": recipe.description,
                "servings": recipe.servings,
                "total_minutes": recipe.duration_minutes,
                "ingredients": [line.raw for line in recipe.ingredients],
                "steps": [step.text for step in recipe.steps],
                "tags": recipe.tags,
                "uses": [
                    name
                    for key, name in wanted.items()
                    if any(
                        _matches(key, {line.food_key})
                        for line in recipe.ingredients
                        if line.food_key
                    )
                ],
                "missing": missing_foods(recipe, wanted)[:10],
            }
        )
        if len(ideas) >= count:
            break
    return ideas
