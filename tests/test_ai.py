"""Tests for the AI Task wrapper."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest

from custom_components.gustl.ai import (
    async_ai_available,
    async_extract_recipe,
    async_generate,
    recipe_from_ai,
)
from custom_components.gustl.models import ImportOrigin
from custom_components.gustl.settings import GustlSettings
from homeassistant.components.ai_task import GenDataTaskResult
from homeassistant.components.ai_task.const import DATA_PREFERENCES
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError

GENERATE = "custom_components.gustl.ai.ai_task.async_generate_data"

AI_RECIPE = {
    "is_recipe": True,
    "name": " Linsen-Dal ",
    "description": "Schnell und wärmend.",
    "servings": 3,
    "total_minutes": "35",
    "ingredients": ["Für das Dal:", "250 g rote Linsen", "400 ml Kokosmilch", ""],
    "steps": ["Linsen 15 Minuten köcheln.", 7, "Mit Koriander servieren."],
    "tags": ["vegan", "indisch"],
}


@pytest.fixture
def settings() -> GustlSettings:
    return GustlSettings(language="de", household_size=2)


@pytest.fixture
def ai_hass(hass: HomeAssistant) -> HomeAssistant:
    """Pretend AI Task is set up."""
    hass.config.components.add("ai_task")
    hass.data[DATA_PREFERENCES] = SimpleNamespace(gen_data_entity_id=None)
    return hass


def test_recipe_from_ai() -> None:
    recipe = recipe_from_ai(AI_RECIPE, origin=ImportOrigin.TEXT, url=None, servings=2)
    assert recipe is not None
    assert recipe.name == "Linsen-Dal"
    assert recipe.servings == 3
    assert recipe.total_minutes == 35
    assert [i.food for i in recipe.ingredients] == ["rote Linsen", "Kokosmilch"]
    assert recipe.ingredients[0].group == "Für das Dal"
    assert [s.text for s in recipe.steps] == [
        "Linsen 15 Minuten köcheln.",
        "7",
        "Mit Koriander servieren.",
    ]
    assert recipe.steps[0].duration_s == 900
    assert recipe.source.origin is ImportOrigin.TEXT


@pytest.mark.parametrize(
    "data",
    [
        {**AI_RECIPE, "is_recipe": False},
        {**AI_RECIPE, "name": ""},
        {**AI_RECIPE, "ingredients": "x", "steps": None},
    ],
)
def test_recipe_from_ai_no_recipe(data: dict) -> None:
    assert recipe_from_ai(data, origin=ImportOrigin.TEXT, url=None, servings=2) is None


def test_recipe_from_ai_bad_numbers() -> None:
    recipe = recipe_from_ai(
        {**AI_RECIPE, "servings": "viele", "prep_minutes": -5, "cook_minutes": None},
        origin=ImportOrigin.PHOTO,
        url=None,
        servings=4,
    )
    assert recipe is not None
    assert recipe.servings == 4
    assert recipe.prep_minutes is None
    assert recipe.cook_minutes is None


async def test_ai_available(hass: HomeAssistant) -> None:
    settings = GustlSettings()
    assert not async_ai_available(hass, settings)
    hass.config.components.add("ai_task")
    hass.data[DATA_PREFERENCES] = SimpleNamespace(gen_data_entity_id=None)
    assert not async_ai_available(hass, settings)
    hass.data[DATA_PREFERENCES].gen_data_entity_id = "ai_task.default"
    assert async_ai_available(hass, settings)
    chosen = GustlSettings(ai_task_entity="ai_task.chosen")
    assert not async_ai_available(hass, chosen)
    hass.states.async_set("ai_task.chosen", "unknown")
    assert async_ai_available(hass, chosen)


async def test_generate_errors(hass: HomeAssistant, settings: GustlSettings) -> None:
    kwargs = {"task_name": "t", "instructions": "i", "structure": None}
    with pytest.raises(HomeAssistantError) as err:
        await async_generate(hass, settings, **kwargs)
    assert err.value.translation_key == "ai_unavailable"

    hass.config.components.add("ai_task")
    for side_effect, key in (
        (ServiceValidationError("no entity"), "ai_unavailable_reason"),
        (HomeAssistantError("timeout"), "ai_failed"),
    ):
        with (
            patch(GENERATE, AsyncMock(side_effect=side_effect)),
            pytest.raises(HomeAssistantError) as err,
        ):
            await async_generate(hass, settings, **kwargs)
        assert err.value.translation_key == key

    with (
        patch(GENERATE, AsyncMock(return_value=GenDataTaskResult("c", "text"))),
        pytest.raises(HomeAssistantError) as err,
    ):
        await async_generate(hass, settings, **kwargs)
    assert err.value.translation_key == "ai_invalid_response"


async def test_extract_recipe_from_text_and_image(
    ai_hass: HomeAssistant, settings: GustlSettings
) -> None:
    mock = AsyncMock(return_value=GenDataTaskResult("c", AI_RECIPE))
    with patch(GENERATE, mock):
        recipe = await async_extract_recipe(ai_hass, settings, text="Rezepttext")
        assert recipe.source.origin is ImportOrigin.TEXT
        assert mock.call_args.kwargs["instructions"].endswith("---\nRezepttext")
        assert "use German" in mock.call_args.kwargs["instructions"]
        assert mock.call_args.kwargs["attachments"] is None

        image = {
            "media_content_id": "media-source://x",
            "media_content_type": "image/jpeg",
        }
        recipe = await async_extract_recipe(ai_hass, settings, attachments=[image])
        assert recipe.source.origin is ImportOrigin.PHOTO
        assert mock.call_args.kwargs["attachments"] == [image]

        recipe = await async_extract_recipe(
            ai_hass, settings, text="Seite", url="https://x.example/r"
        )
        assert recipe.source.origin is ImportOrigin.URL
        assert recipe.source.url == "https://x.example/r"

    with (
        patch(
            GENERATE,
            AsyncMock(return_value=GenDataTaskResult("c", {"is_recipe": False})),
        ),
        pytest.raises(HomeAssistantError) as err,
    ):
        await async_extract_recipe(ai_hass, settings, text="Wetterbericht")
    assert err.value.translation_key == "ai_no_recipe"
