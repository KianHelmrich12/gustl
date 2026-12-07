"""Tests for the Gustl triggers and conditions."""

from collections.abc import AsyncGenerator
from datetime import date, datetime, timedelta
import json
from typing import Any

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant.common import (
    MockConfigEntry,
    async_fire_time_changed,
    async_mock_service,
)

from custom_components.gustl.const import DOMAIN
from homeassistant.components import automation
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util


@pytest.fixture(autouse=True)
def _freeze(freezer: FrozenDateTimeFactory) -> None:
    freezer.move_to("2026-12-07T17:00:00+01:00")


@pytest.fixture
async def calls(hass: HomeAssistant) -> AsyncGenerator[list[ServiceCall]]:
    """Record test.automation calls; turn automations off afterwards."""
    yield async_mock_service(hass, "test", "automation")
    if hass.services.has_service(automation.DOMAIN, "turn_off"):
        await hass.services.async_call(
            automation.DOMAIN, "turn_off", {"entity_id": "all"}, blocking=True
        )
        await hass.async_block_till_done()


async def _automation(
    hass: HomeAssistant,
    trigger: str,
    options: dict[str, Any] | None = None,
    conditions: list[dict[str, Any]] | None = None,
) -> None:
    assert await async_setup_component(
        hass,
        automation.DOMAIN,
        {
            automation.DOMAIN: {
                "triggers": {
                    "trigger": f"{DOMAIN}.{trigger}",
                    "options": options or {},
                },
                "conditions": conditions or [],
                "actions": {
                    "action": "test.automation",
                    "data": {"payload": "{{ trigger | tojson }}"},
                },
            }
        },
    )
    await hass.async_block_till_done()


async def _call(hass: HomeAssistant, service: str, data: dict | None = None):
    return await hass.services.async_call(
        DOMAIN, service, data or {}, blocking=True, return_response=True
    )


async def _recipe(hass: HomeAssistant) -> str:
    result = await _call(
        hass,
        "create_recipe",
        {"name": "Ofengemüse", "steps": ["Ofen auf 200 °C vorheizen.", "Backen."]},
    )
    return result["recipe"]["id"]


def _payload(call: ServiceCall) -> dict[str, Any]:
    payload = call.data["payload"]
    return json.loads(payload) if isinstance(payload, str) else dict(payload)


async def test_cooking_triggers(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    calls: list[ServiceCall],
) -> None:
    """Cooking started, step and finished triggers fire with the event data."""
    await _automation(hass, "cooking_started")
    recipe_id = await _recipe(hass)
    await _call(hass, "start_cooking", {"recipe_id": recipe_id})
    await hass.async_block_till_done()
    assert len(calls) == 1
    assert _payload(calls[0])["recipe"] == "Ofengemüse"


async def test_cooking_step_trigger(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    calls: list[ServiceCall],
) -> None:
    """The step trigger fires at the first and every further step."""
    await _automation(hass, "cooking_step")
    recipe_id = await _recipe(hass)
    await _call(hass, "start_cooking", {"recipe_id": recipe_id})
    await _call(hass, "cooking_step", {"action": "next"})
    await hass.async_block_till_done()
    assert [_payload(c)["step"] for c in calls] == [1, 2]
    assert _payload(calls[0])["temperature_c"] == 200


@pytest.mark.parametrize(
    ("result", "cooked", "fires"),
    [
        ("any", True, True),
        ("cooked", True, True),
        ("cooked", False, False),
        ("cancelled", False, True),
        ("cancelled", True, False),
    ],
)
async def test_cooking_finished_trigger(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    calls: list[ServiceCall],
    result: str,
    cooked: bool,
    fires: bool,
) -> None:
    """The finished trigger can be limited to cooked or cancelled."""
    await _automation(hass, "cooking_finished", {"result": result})
    recipe_id = await _recipe(hass)
    await _call(hass, "start_cooking", {"recipe_id": recipe_id})
    await hass.services.async_call(
        DOMAIN, "finish_cooking", {"cooked": cooked}, blocking=True
    )
    await hass.async_block_till_done()
    assert len(calls) == (1 if fires else 0)


async def test_meal_starts_soon(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    calls: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
    today: date,
) -> None:
    """The trigger fires the chosen minutes before a planned meal."""
    await _automation(hass, "meal_starts_soon", {"slot": "dinner", "minutes": 30})
    recipe_id = await _recipe(hass)
    await _call(
        hass,
        "set_meal",
        {"date": today.isoformat(), "slot": "dinner", "recipe_id": recipe_id},
    )

    for minute in ("17:59:00", "18:00:00", "18:01:00"):
        now = dt_util.as_utc(
            datetime.fromisoformat(f"{today.isoformat()}T{minute}+01:00")
        )
        freezer.move_to(now)
        async_fire_time_changed(hass, now)
        await hass.async_block_till_done()

    assert len(calls) == 1
    payload = _payload(calls[0])
    assert payload["title"] == "Ofengemüse"
    assert payload["slot"] == "dinner"
    assert payload["start"].startswith(f"{today.isoformat()}T18:30")


async def test_meal_starts_soon_without_meal(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    calls: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
    today: date,
) -> None:
    """Nothing fires for an empty or cooked slot."""
    await _automation(hass, "meal_starts_soon", {"minutes": 0})
    now = dt_util.as_utc(datetime.fromisoformat(f"{today.isoformat()}T18:30:00+01:00"))
    freezer.move_to(now)
    async_fire_time_changed(hass, now)
    await hass.async_block_till_done()
    assert calls == []


async def test_pantry_item_expiring(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    calls: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
    today: date,
) -> None:
    """The trigger fires once a day for items due in the chosen days."""
    await _automation(hass, "pantry_item_expiring", {"days": 1, "time": "08:00:00"})
    for item, due in (("Joghurt", 1), ("Feta", 2), ("Milch", 0)):
        await hass.services.async_call(
            "todo",
            "add_item",
            {"item": item, "due_date": (today + timedelta(days=due + 1)).isoformat()},
            target={"entity_id": "todo.gustl_vorrat"},
            blocking=True,
        )
    tomorrow = today + timedelta(days=1)
    now = dt_util.as_utc(
        datetime.fromisoformat(f"{tomorrow.isoformat()}T08:00:00+01:00")
    )
    freezer.move_to(now)
    async_fire_time_changed(hass, now)
    await hass.async_block_till_done()

    assert [_payload(c)["summary"] for c in calls] == ["Joghurt"]
    assert _payload(calls[0])["due"] == (tomorrow + timedelta(days=1)).isoformat()


async def test_triggers_without_entry(
    hass: HomeAssistant,
    hass_tz: HomeAssistant,
    calls: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
    config_entry: MockConfigEntry,
) -> None:
    """Time based triggers stay quiet while Gustl is not loaded."""
    config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await _automation(hass, "meal_starts_soon", {"minutes": 0})
    await _automation(hass, "pantry_item_expiring", {"days": 0, "time": "17:01:00"})
    assert await hass.config_entries.async_unload(config_entry.entry_id)
    now = dt_util.utcnow() + timedelta(minutes=1)
    freezer.move_to(now)
    async_fire_time_changed(hass, now)
    await hass.async_block_till_done()
    assert calls == []


async def _condition_automation(
    hass: HomeAssistant, condition: str, options: dict[str, Any] | None = None
) -> None:
    assert await async_setup_component(
        hass,
        automation.DOMAIN,
        {
            automation.DOMAIN: {
                "triggers": {"trigger": "event", "event_type": "gustl_test"},
                "conditions": {
                    "condition": f"{DOMAIN}.{condition}",
                    "options": options or {},
                },
                "actions": {"action": "test.automation"},
            }
        },
    )
    await hass.async_block_till_done()


async def _fire(hass: HomeAssistant) -> None:
    hass.bus.async_fire("gustl_test")
    await hass.async_block_till_done()


async def test_is_cooking_condition(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    calls: list[ServiceCall],
) -> None:
    """The condition passes only while cooking."""
    await _condition_automation(hass, "is_cooking")
    await _fire(hass)
    assert len(calls) == 0
    await _call(hass, "start_cooking", {"recipe_id": await _recipe(hass)})
    await _fire(hass)
    assert len(calls) == 1


@pytest.mark.parametrize(
    ("options", "passes"),
    [
        ({}, True),
        ({"slot": "dinner"}, True),
        ({"slot": "lunch"}, False),
        ({"day": "tomorrow"}, False),
    ],
)
async def test_meal_planned_condition(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    calls: list[ServiceCall],
    today: date,
    options: dict[str, Any],
    passes: bool,
) -> None:
    """The condition checks planned meals of today or tomorrow."""
    await _condition_automation(hass, "meal_planned", options)
    await _call(
        hass,
        "set_meal",
        {"date": today.isoformat(), "slot": "dinner", "title": "Pizza"},
    )
    await _fire(hass)
    assert len(calls) == (1 if passes else 0)
