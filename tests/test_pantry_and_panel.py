"""Tests for the pantry, the sensors, the websocket API and the frontend."""

from datetime import date
from unittest.mock import AsyncMock, patch

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed
from pytest_homeassistant.typing import WebSocketGenerator

from custom_components.gustl import PLATFORMS
from custom_components.gustl.const import DOMAIN, ConfKey, Slot
from custom_components.gustl.frontend import (
    async_register_panel,
    async_remove_panel,
    async_setup_frontend,
)
from custom_components.gustl.models import (
    MealPlanEntry,
    Recipe,
    ShoppingItem,
    ShoppingStatus,
)
from custom_components.gustl.planning import SlotRequest, candidates, rule_based_plan
from custom_components.gustl.recipes.ingredients import parse_ingredient
from custom_components.gustl.settings import GustlSettings
from custom_components.gustl.shopping import build_shopping_items, manual_item
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

SHOPPING = "todo.gustl_einkaufsliste"
PANTRY = "todo.gustl_vorrat"


@pytest.fixture(autouse=True)
def _freeze(freezer: FrozenDateTimeFactory) -> None:
    freezer.move_to("2026-12-07T10:00:00+01:00")


async def _call(hass: HomeAssistant, service: str, data: dict | None = None):
    return await hass.services.async_call(
        DOMAIN, service, data or {}, blocking=True, return_response=True
    )


async def _todo(hass: HomeAssistant, service: str, entity_id: str, **data) -> None:
    await hass.services.async_call(
        "todo", service, data, target={"entity_id": entity_id}, blocking=True
    )


async def _items(hass: HomeAssistant, entity_id: str) -> list[dict]:
    result = await hass.services.async_call(
        "todo",
        "get_items",
        {},
        target={"entity_id": entity_id},
        blocking=True,
        return_response=True,
    )
    return result[entity_id]["items"]


async def test_pantry_list_and_expiring_sensor(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    await _todo(hass, "add_item", PANTRY, item="500 g Quark", due_date="2026-12-09")
    await _todo(hass, "add_item", PANTRY, item="Reis")
    await _todo(hass, "add_item", PANTRY, item="Joghurt", due_date="2026-12-20")
    items = await _items(hass, PANTRY)
    assert [(i["summary"], i.get("due")) for i in items] == [
        ("500 g Quark", "2026-12-09"),
        ("Reis", None),
        ("Joghurt", "2026-12-20"),
    ]
    stored = init_integration.runtime_data.pantry.items[0]
    assert (stored.quantity, stored.unit, stored.due) == (500, "g", date(2026, 12, 9))

    state = hass.states.get("sensor.gustl_bald_ablaufend")
    assert state.state == "1"
    assert state.attributes["items"] == [
        {"summary": "500 g Quark", "due": "2026-12-09"}
    ]

    await _todo(hass, "update_item", PANTRY, item="Joghurt", due_date="2026-12-10")
    assert hass.states.get("sensor.gustl_bald_ablaufend").state == "2"
    # Used up items do not count.
    await _todo(hass, "update_item", PANTRY, item="500 g Quark", status="completed")
    assert hass.states.get("sensor.gustl_bald_ablaufend").state == "1"

    # The sensor follows the date.
    freezer.move_to("2026-12-17T00:00:05+01:00")
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get("sensor.gustl_bald_ablaufend").state == "1"


async def test_bought_items_move_to_pantry(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    await _todo(hass, "add_item", SHOPPING, item="2 l Milch")
    await _todo(hass, "update_item", SHOPPING, item="2 l Milch", status="completed")
    # Checking off again (or editing a checked item) adds nothing.
    await _todo(hass, "update_item", SHOPPING, item="2 l Milch", description="x")
    pantry = init_integration.runtime_data.pantry.items
    assert [(i.summary, i.quantity, i.unit) for i in pantry] == [("2 l Milch", 2, "l")]

    hass.config_entries.async_update_entry(
        init_integration,
        options={**init_integration.options, ConfKey.SHOPPING_TO_PANTRY: False},
    )
    await hass.config_entries.async_reload(init_integration.entry_id)
    await _todo(hass, "add_item", SHOPPING, item="Brot")
    await _todo(hass, "update_item", SHOPPING, item="Brot", status="completed")
    assert len(init_integration.runtime_data.pantry.items) == 1


def test_shopping_subtracts_pantry() -> None:
    recipe = Recipe(
        name="Auflauf",
        servings=2,
        ingredients=[
            parse_ingredient(line)
            for line in ("500 g Mehl", "3 Eier", "200 ml Sahne", "1 Zwiebel", "Reis")
        ],
    )
    entry = MealPlanEntry(day=date(2026, 12, 7), slot="dinner", title="x",
                          recipe_id=recipe.id)  # fmt: skip
    pantry = [
        manual_item("200 g Mehl"),
        manual_item("Eier"),
        manual_item("1 l Sahne"),
        manual_item("2 Zwiebeln"),
        manual_item("Reis"),
        manual_item("1 Stück Ingwer"),
        ShoppingItem(summary="?", food_key=""),
    ]
    pantry[4].status = ShoppingStatus.COMPLETED
    items = build_shopping_items(
        [entry], {recipe.id: recipe}, default_servings=2, language="de", pantry=pantry
    )
    assert [i.summary for i in items] == ["300 g Mehl", "Reis"]


def test_planner_prefers_expiring_food() -> None:
    settings = GustlSettings()
    spinach = Recipe(
        name="Spinatpasta",
        total_minutes=20,
        ingredients=[parse_ingredient("200 g Spinat")],
    )
    other = Recipe(
        name="Tomatenpasta",
        total_minutes=20,
        ingredients=[parse_ingredient("400 g Tomaten")],
    )
    pool = candidates(settings, [other, spinach], [], {"spinat": "Spinat"})
    assert next(c for c in pool if c.recipe is spinach).uses_expiring == ["Spinat"]
    result = rule_based_plan(
        [SlotRequest(date(2026, 12, 7), Slot.DINNER, 30)],
        pool,
        no_repeat_days=7,
        seed=3,
    )
    assert result.meals[0].title == "Spinatpasta"


async def test_next_meal_sensor(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    sensor = "sensor.gustl_nachste_mahlzeit"
    assert hass.states.get(sensor).state == "unknown"
    await _call(
        hass, "set_meal", {"date": "2026-12-07", "slot": "lunch", "title": "Suppe"}
    )
    await _call(
        hass, "set_meal", {"date": "2026-12-07", "slot": "dinner", "title": "Curry"}
    )
    state = hass.states.get(sensor)
    assert state.state == "Suppe"
    assert state.attributes["slot"] == "lunch"
    assert state.attributes["start"] == "2026-12-07T12:30:00+01:00"

    # During lunch it is still the next meal; afterwards dinner.
    freezer.move_to("2026-12-07T13:00:00+01:00")
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get(sensor).state == "Suppe"
    freezer.move_to("2026-12-07T13:30:00+01:00")
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get(sensor).state == "Curry"


async def test_websocket_api(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    hass_ws_client: WebSocketGenerator,
) -> None:
    recipe = await _call(
        hass,
        "create_recipe",
        {"name": "Dal", "ingredients": ["250 g Linsen"], "steps": ["Kochen."]},
    )
    recipe_id = recipe["recipe"]["id"]
    await _call(
        hass,
        "set_meal",
        {"date": "2026-12-08", "slot": "dinner", "recipe_id": recipe_id},
    )
    await _call(hass, "add_to_shopping_list", {"items": ["2 l Milch"]})
    client = await hass_ws_client(hass)

    await client.send_json_auto_id({"type": "gustl/overview", "days": 3})
    msg = await client.receive_json()
    assert msg["success"]
    result = msg["result"]
    assert result["start_date"] == "2026-12-07"
    assert result["end_date"] == "2026-12-09"
    assert result["settings"]["slots"] == ["lunch", "dinner"]
    assert result["settings"]["slot_times"]["dinner"] == "18:30"
    assert result["entities"]["cooking_timers"] == "timer_list.gustl_kochtimer"
    assert [r["name"] for r in result["recipes"]] == ["Dal"]
    assert [m["title"] for m in result["meals"]] == ["Dal"]
    assert result["cooking"] == {"active": False}
    assert [(i["summary"], i["aisle"], i["done"]) for i in result["shopping"]] == [
        ("2 l Milch", "dairy", False)
    ]
    assert result["aisles"][0] == "produce"
    assert result["aisles"][-1] == "other"

    await client.send_json_auto_id(
        {"type": "gustl/recipe", "recipe_id": recipe_id, "servings": 4}
    )
    msg = await client.receive_json()
    # Created with the household size (2) as servings.
    assert msg["result"]["ingredients_text"] == ["500 g Linsen"]
    await client.send_json_auto_id({"type": "gustl/recipe", "recipe_id": "nope"})
    msg = await client.receive_json()
    assert not msg["success"]

    await client.send_json_auto_id({"type": "gustl/subscribe"})
    msg = await client.receive_json()
    assert msg["success"]
    await _call(hass, "start_cooking", {"recipe_id": recipe_id})
    seen = set()
    while "cooking" not in seen:
        event = await client.receive_json()
        seen.add(event["event"]["changed"])
    await _todo(hass, "add_item", PANTRY, item="Reis")
    event = await client.receive_json()
    assert event["event"] == {"changed": "pantry"}

    await hass.config_entries.async_unload(init_integration.entry_id)
    for payload in (
        {"type": "gustl/overview"},
        {"type": "gustl/recipe", "recipe_id": recipe_id},
        {"type": "gustl/subscribe"},
    ):
        await client.send_json_auto_id(payload)
        msg = await client.receive_json()
        while msg.get("type") == "event":
            msg = await client.receive_json()
        assert msg["error"]["code"] == "not_loaded"


async def test_frontend_registration(hass: HomeAssistant) -> None:
    assert await async_setup_frontend(hass) is None
    await async_register_panel(hass, None)
    async_remove_panel(hass)

    hass.config.components.add("frontend")
    hass.http = AsyncMock()
    with (
        patch("custom_components.gustl.frontend.frontend.add_extra_js_url") as extra,
        patch(
            "custom_components.gustl.frontend.panel_custom.async_register_panel"
        ) as panel,
        patch("custom_components.gustl.frontend.frontend.async_remove_panel") as remove,
    ):
        url = await async_setup_frontend(hass)
        assert url is not None
        assert url.startswith("/gustl_frontend/gustl.js?v=")
        extra.assert_called_once_with(hass, url)
        await async_register_panel(hass, url)
        assert panel.call_args.kwargs["webcomponent_name"] == "gustl-panel"
        assert panel.call_args.kwargs["module_url"] == url
        async_remove_panel(hass)
        remove.assert_called_once_with(hass, "gustl", warn_if_unknown=False)


def test_platforms() -> None:
    assert Platform.TIMER_LIST in PLATFORMS
