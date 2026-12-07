"""AI features of Gustl, all through Home Assistant's AI Task integration.

Gustl never talks to an AI provider itself. Every call goes through
``ai_task.async_generate_data`` with a structure; the answer is then checked
here, because AI Task does not validate it against the structure.
"""

from __future__ import annotations

from typing import Any

import probatio

from homeassistant.components import ai_task
from homeassistant.components.ai_task.const import DATA_PREFERENCES
from homeassistant.core import Context, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError

from .const import DOMAIN, LOGGER
from .models import ImportOrigin, Recipe, Source
from .recipes.jsonld import ingredient_lines, make_step
from .recipes.text import clean_text
from .settings import GustlSettings

LANGUAGE_NAMES = {"de": "German", "en": "English"}

RECIPE_STRUCTURE = probatio.Schema(
    {
        probatio.Required(
            "is_recipe", description="False if the input contains no recipe"
        ): bool,
        probatio.Required("name", description="Title of the recipe"): str,
        probatio.Optional("description", description="One or two sentences"): str,
        probatio.Optional("servings", description="Number of servings"): float,
        probatio.Optional("prep_minutes"): int,
        probatio.Optional("cook_minutes"): int,
        probatio.Optional("total_minutes"): int,
        probatio.Required(
            "ingredients",
            description="One ingredient per entry with quantity and unit, "
            'e.g. "200 g Mehl"; a heading ends with a colon',
        ): [str],
        probatio.Required("steps", description="One step per entry"): [str],
        probatio.Optional("tags", description="e.g. vegetarian, pasta, quick"): [str],
    }
)


@callback
def async_ai_available(hass: HomeAssistant, settings: GustlSettings) -> bool:
    """Return whether an AI Task entity can be used."""
    if "ai_task" not in hass.config.components:
        return False
    if settings.ai_task_entity:
        return hass.states.get(settings.ai_task_entity) is not None
    preferences = hass.data.get(DATA_PREFERENCES)
    return bool(preferences and preferences.gen_data_entity_id)


async def async_generate(
    hass: HomeAssistant,
    settings: GustlSettings,
    *,
    task_name: str,
    instructions: str,
    structure: probatio.Schema,
    attachments: list[dict[str, str]] | None = None,
    context: Context | None = None,
) -> dict[str, Any]:
    """Run an AI Task and return its structured answer."""
    if "ai_task" not in hass.config.components:
        raise HomeAssistantError(
            translation_domain=DOMAIN, translation_key="ai_unavailable"
        )
    try:
        result = await ai_task.async_generate_data(
            hass,
            task_name=task_name,
            entity_id=settings.ai_task_entity,
            instructions=instructions,
            structure=structure,
            attachments=attachments,
            context=context,
        )
    except ServiceValidationError as err:
        # No entity configured, entity missing or attachments not supported.
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="ai_unavailable_reason",
            translation_placeholders={"error": str(err)},
        ) from err
    except HomeAssistantError as err:
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="ai_failed",
            translation_placeholders={"error": str(err)},
        ) from err
    if not isinstance(result.data, dict):
        LOGGER.debug("Unexpected AI answer for %s: %r", task_name, result.data)
        raise HomeAssistantError(
            translation_domain=DOMAIN, translation_key="ai_invalid_response"
        )
    return result.data


def _str_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return [text for item in value if (text := clean_text(item))]


def _minutes(value: Any) -> int | None:
    try:
        minutes = round(float(value))
    except TypeError, ValueError:
        return None
    return minutes if 0 < minutes <= 10080 else None


def recipe_from_ai(
    data: dict[str, Any], *, origin: ImportOrigin, url: str | None, servings: float
) -> Recipe | None:
    """Build a recipe from an AI answer, or ``None`` if it holds no recipe."""
    name = clean_text(data.get("name"))
    ingredients = ingredient_lines(_str_list(data.get("ingredients")))
    steps = [make_step(text) for text in _str_list(data.get("steps"))]
    if data.get("is_recipe") is False or not name or not (ingredients or steps):
        return None
    try:
        parsed_servings = float(data.get("servings") or 0)
    except TypeError, ValueError:
        parsed_servings = 0
    return Recipe(
        name=name,
        description=clean_text(data.get("description")) or None,
        servings=parsed_servings if 0 < parsed_servings <= 100 else servings,
        prep_minutes=_minutes(data.get("prep_minutes")),
        cook_minutes=_minutes(data.get("cook_minutes")),
        total_minutes=_minutes(data.get("total_minutes")),
        ingredients=ingredients,
        steps=steps,
        tags=_str_list(data.get("tags"))[:15],
        source=Source(origin=origin, url=url),
    )


async def async_extract_recipe(
    hass: HomeAssistant,
    settings: GustlSettings,
    *,
    text: str | None = None,
    attachments: list[dict[str, str]] | None = None,
    url: str | None = None,
    context: Context | None = None,
) -> Recipe:
    """Extract a recipe from text (e.g. a web page) or an image."""
    language = LANGUAGE_NAMES.get(settings.language, settings.language)
    source = "the attached image" if attachments else "the text below"
    instructions = (
        f"Extract the cooking recipe from {source}. Copy ingredients and steps "
        "faithfully, keep their original language and do not invent anything. "
        "Write each ingredient as one line with quantity, unit and food. "
        "Convert times to minutes. If there is no recipe, set is_recipe to false. "
        f"If you need to write new text (e.g. a description), use {language}."
    )
    if text:
        instructions += f"\n\n---\n{text}"
    data = await async_generate(
        hass,
        settings,
        task_name="Gustl: extract recipe",
        instructions=instructions,
        structure=RECIPE_STRUCTURE,
        attachments=attachments,
        context=context,
    )
    recipe = recipe_from_ai(
        data,
        origin=(
            ImportOrigin.PHOTO
            if attachments
            else ImportOrigin.URL
            if url
            else ImportOrigin.TEXT
        ),
        url=url,
        servings=settings.household_size,
    )
    if recipe is None:
        raise HomeAssistantError(
            translation_domain=DOMAIN, translation_key="ai_no_recipe"
        )
    return recipe
