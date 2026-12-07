"""Tests for taking cooked ingredients out of the pantry."""

from datetime import date

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.gustl.const import DOMAIN, ConfKey
from custom_components.gustl.models import ShoppingStatus
from custom_components.gustl.pantry import consume
from custom_components.gustl.recipes.ingredients import parse_ingredient
from custom_components.gustl.shopping import manual_item
from homeassistant.core import HomeAssistant

PANTRY = "todo.gustl_vorrat"


def _lines(*texts: str):
    return [parse_ingredient(t) for t in texts]


def test_consume_reduces_and_uses_up() -> None:
    """Quantities are subtracted within a unit family; zero means used up."""
    pantry = [
        manual_item("1 kg Mehl"),
        manual_item("6 Eier"),
        manual_item("250 ml Milch"),
        manual_item("Feta"),
        manual_item("500 g Salz"),
    ]
    changes = {
        c.before: c.after.summary if c.after else None
        for c in consume(
            _lines(
                "300 g Mehl",
                "2 Eier",
                "500 ml Milch",
                "200 g Feta",
                "1 TL Salz",
                "1 l Wasser",
            ),
            pantry,
            "de",
        )
    }
    assert changes == {
        "1 kg Mehl": "0,7 kg Mehl",
        "6 Eier": "4 Eier",
        "250 ml Milch": None,
    }


def test_consume_earliest_due_first_and_across_items() -> None:
    """Items that expire first are used first, then the next one."""
    old = manual_item("200 g Quark")
    old.due = date(2026, 12, 8)
    new = manual_item("500 g Quark")
    new.due = date(2026, 12, 20)
    done = manual_item("1 kg Quark")
    done.status = ShoppingStatus.COMPLETED
    changes = consume(_lines("300 g Quark"), [new, done, old], "de")
    assert [(c.uid, c.after.summary if c.after else None) for c in changes] == [
        (old.uid, None),
        (new.uid, "400 g Quark"),
    ]


def test_consume_skips_other_units_and_optional() -> None:
    """Different unit families and optional ingredients leave the pantry alone."""
    pantry = [manual_item("2 Zwiebeln"), manual_item("100 g Butter")]
    lines = _lines("200 g Zwiebeln", "50 g Butter")
    lines[1].optional = True
    assert consume(lines, pantry, "de") == []


async def _items(hass: HomeAssistant) -> list[str]:
    result = await hass.services.async_call(
        "todo",
        "get_items",
        {},
        target={"entity_id": PANTRY},
        blocking=True,
        return_response=True,
    )
    return [i["summary"] for i in result[PANTRY]["items"]]


async def _setup(hass: HomeAssistant) -> str:
    for item in ("1 kg Kartoffeln", "Öl", "100 ml Sahne"):
        await hass.services.async_call(
            "todo",
            "add_item",
            {"item": item},
            target={"entity_id": PANTRY},
            blocking=True,
        )
    result = await hass.services.async_call(
        DOMAIN,
        "create_recipe",
        {
            "name": "Kartoffelgratin",
            "servings": 2,
            "ingredients": ["600 g Kartoffeln", "2 EL Öl", "200 ml Sahne"],
            "steps": ["Schichten und backen."],
        },
        blocking=True,
        return_response=True,
    )
    return result["recipe"]["id"]


async def test_consume_pantry_action(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """The action previews or applies the changes for the chosen servings."""
    recipe_id = await _setup(hass)
    preview = await hass.services.async_call(
        DOMAIN,
        "consume_pantry",
        {"recipe_id": recipe_id, "servings": 1, "dry_run": True},
        blocking=True,
        return_response=True,
    )
    assert {c["before"]: c["after"] for c in preview["changes"]} == {
        "1 kg Kartoffeln": "0,7 kg Kartoffeln",
        "100 ml Sahne": None,
    }
    assert await _items(hass) == ["1 kg Kartoffeln", "Öl", "100 ml Sahne"]

    await hass.services.async_call(
        DOMAIN, "consume_pantry", {"recipe_id": recipe_id}, blocking=True
    )
    assert await _items(hass) == ["0,4 kg Kartoffeln", "Öl"]


@pytest.mark.parametrize(("enabled", "expected"), [(True, 2), (False, 3)])
async def test_finish_cooking_consumes(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    enabled: bool,
    expected: int,
) -> None:
    """With the option on, cooking a recipe takes it out of the pantry."""
    hass.config_entries.async_update_entry(
        init_integration,
        options={**init_integration.options, ConfKey.CONSUME_PANTRY: enabled},
    )
    await hass.config_entries.async_reload(init_integration.entry_id)
    recipe_id = await _setup(hass)
    await hass.services.async_call(
        DOMAIN, "start_cooking", {"recipe_id": recipe_id}, blocking=True
    )
    await hass.services.async_call(DOMAIN, "finish_cooking", {}, blocking=True)
    assert len(await _items(hass)) == expected
