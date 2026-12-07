"""Tests for "what can I cook?" and adding to the shopping list."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.gustl.const import DOMAIN, ConfKey
from custom_components.gustl.recipes.ingredients import food_key
from custom_components.gustl.suggest import same_food
from homeassistant.components.ai_task import GenDataTaskResult
from homeassistant.components.ai_task.const import DATA_PREFERENCES
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError

GENERATE = "custom_components.gustl.ai.ai_task.async_generate_data"
SHOPPING = "todo.gustl_einkaufsliste"
PANTRY = "todo.gustl_vorrat"


def _enable_ai(hass: HomeAssistant) -> None:
    hass.config.components.add("ai_task")
    hass.data[DATA_PREFERENCES] = SimpleNamespace(gen_data_entity_id="ai_task.x")


async def _call(hass: HomeAssistant, service: str, data: dict | None = None):
    return await hass.services.async_call(
        DOMAIN, service, data or {}, blocking=True, return_response=True
    )


async def _add(hass: HomeAssistant, entity_id: str, *items: str) -> None:
    for item in items:
        await hass.services.async_call(
            "todo",
            "add_item",
            {"item": item},
            target={"entity_id": entity_id},
            blocking=True,
        )


async def _items(hass: HomeAssistant, entity_id: str) -> list[str]:
    result = await hass.services.async_call(
        "todo",
        "get_items",
        {},
        target={"entity_id": entity_id},
        blocking=True,
        return_response=True,
    )
    return [i["summary"] for i in result[entity_id]["items"]]


async def _recipe(hass: HomeAssistant, name: str, ingredients: list[str]) -> str:
    result = await _call(
        hass, "create_recipe", {"name": name, "servings": 2, "ingredients": ingredients}
    )
    return result["recipe"]["id"]


IDEAS = {
    "ideas": [
        {
            "name": "Zucchini-Risotto",
            "description": "Nutzt die Zucchini.",
            "total_minutes": 35,
            "ingredients": ["1 Zucchini", "200 g Risottoreis", "1 TL Salz"],
            "steps": ["Reis anrösten.", "Zucchini zugeben."],
        },
        {"name": "Erdnuss-Curry", "ingredients": ["2 EL Erdnüsse"], "steps": ["Kochen."]},
        {"name": "Hähnchen-Pfanne", "ingredients": ["300 g Hähnchen"], "steps": ["Braten."]},
        {"name": "", "ingredients": [], "steps": []},
        "kaputt",
    ]
}  # fmt: skip


async def test_suggest_from_pantry_and_ai(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """Recipes using the pantry come first; AI ideas are checked."""
    await _recipe(hass, "Zucchini-Pasta", ["1 Zucchini", "200 g Nudeln", "Salz"])
    await _recipe(hass, "Kartoffelsuppe", ["1 kg Kartoffeln"])
    await _add(hass, PANTRY, "2 Zucchini", "Feta")
    _enable_ai(hass)
    mock = AsyncMock(return_value=GenDataTaskResult("c", IDEAS))
    with patch(GENERATE, mock):
        result = await _call(hass, "suggest_meals", {"wishes": "schnell", "ideas": 2})

    assert result["available"] == ["2 Zucchini", "Feta"]
    assert [r["recipe"] for r in result["recipes"]] == ["Zucchini-Pasta"]
    assert result["recipes"][0]["missing"] == ["Nudeln"]
    # Exclusions (Erdnüsse) and the vegetarian diet (Hähnchen) filter ideas.
    assert [i["name"] for i in result["ideas"]] == ["Zucchini-Risotto"]
    assert result["ideas"][0]["missing"] == ["Risottoreis"]
    assert result["ideas"][0]["uses"] == ["2 Zucchini"]
    instructions = mock.call_args.kwargs["instructions"]
    assert "Food at hand: 2 Zucchini, Feta." in instructions
    assert "Wishes of the household: schnell" in instructions
    assert "Zucchini-Pasta" in instructions  # known dishes are not suggested again
    assert "Erdnüsse" not in instructions


async def test_suggest_with_ingredients_without_ai(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """Given ingredients replace the pantry; without AI there are no ideas."""
    await _recipe(hass, "Kartoffelsuppe", ["1 kg Kartoffeln", "1 Zwiebel"])
    result = await _call(
        hass, "suggest_meals", {"ingredients": ["Kartoffeln"], "max_minutes": 30}
    )
    assert [r["recipe"] for r in result["recipes"]] == ["Kartoffelsuppe"]
    assert result["ideas"] == []
    with pytest.raises(ServiceValidationError):
        await _call(hass, "suggest_meals", {"use_ai": True})


async def test_add_recipe_to_shopping_list(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """Only what is missing is added, scaled to the servings."""
    recipe_id = await _recipe(
        hass, "Gratin", ["600 g Kartoffeln", "200 ml Sahne", "Salz", "1 Zwiebel"]
    )
    await _add(hass, PANTRY, "1 kg Kartoffeln")
    result = await _call(
        hass,
        "add_to_shopping_list",
        {"recipe_id": recipe_id, "servings": 4, "items": ["2 l Milch"]},
    )
    assert result["added"] == ["2 l Milch", "400 ml Sahne", "2 Zwiebel"]
    assert await _items(hass, SHOPPING) == ["2 l Milch", "400 ml Sahne", "2 Zwiebel"]

    everything = await _call(
        hass, "add_to_shopping_list", {"recipe_id": recipe_id, "only_missing": False}
    )
    assert everything["added"] == ["600 g Kartoffeln", "200 ml Sahne", "1 Zwiebel"]

    # Food named as at hand replaces the pantry.
    at_hand = await _call(
        hass,
        "add_to_shopping_list",
        {"recipe_id": recipe_id, "ingredients": ["Zwiebel", "Sahne"]},
    )
    assert at_hand["added"] == ["600 g Kartoffeln"]
    with pytest.raises(ServiceValidationError):
        await _call(hass, "add_to_shopping_list", {})


async def test_ai_off_by_option(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """use_ai false never calls AI."""
    hass.config_entries.async_update_entry(
        init_integration, options={**init_integration.options, ConfKey.DISLIKES: []}
    )
    _enable_ai(hass)
    with patch(GENERATE, AsyncMock()) as mock:
        result = await _call(hass, "suggest_meals", {"use_ai": False})
    mock.assert_not_called()
    assert result == {"available": [], "recipes": [], "ideas": []}


async def test_ideas_respect_dislikes_time_and_count(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """Disliked ideas are dropped, time is passed on, the count is kept."""
    hass.config_entries.async_update_entry(
        init_integration,
        options={**init_integration.options, ConfKey.DISLIKES: ["Pilze"]},
    )
    await hass.config_entries.async_reload(init_integration.entry_id)
    _enable_ai(hass)
    answer = {
        "ideas": [
            {
                "name": "Pilzpfanne",
                "ingredients": ["300 g Pilze"],
                "steps": ["Braten."],
            },
            {"name": "Omelett", "ingredients": ["3 Eier"], "steps": ["Braten."]},
            {"name": "Rührei", "ingredients": ["3 Eier"], "steps": ["Braten."]},
        ]
    }
    mock = AsyncMock(return_value=GenDataTaskResult("c", answer))
    with patch(GENERATE, mock):
        result = await _call(
            hass,
            "suggest_meals",
            {"ingredients": ["Eier"], "ideas": 1, "max_minutes": 15},
        )
    assert [i["name"] for i in result["ideas"]] == ["Omelett"]
    assert "at most 15 minutes" in mock.call_args.kwargs["instructions"]


@pytest.mark.parametrize(
    ("first", "second", "same"),
    [
        ("Linsen", "rote Linsen", True),
        ("Knoblauch", "Knoblauchzehen", True),
        ("Tomaten", "passierte Tomaten", True),
        ("Zwiebel", "Zwiebeln", True),
        ("Milch", "Kokosmilch", False),
        ("Hack", "Rinderhack", False),
        ("Feta", "Butter", False),
    ],
)
def test_same_food(first: str, second: str, same: bool) -> None:
    """Compounds only match from the front, not "Milch" in "Kokosmilch"."""
    assert same_food(food_key(first), food_key(second)) is same
    assert same_food(food_key(second), food_key(first)) is same
