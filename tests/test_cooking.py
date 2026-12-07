"""Tests for cooking mode, cooking timers and the cooking sensor."""

from datetime import date, timedelta

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant.common import (
    MockConfigEntry,
    async_capture_events,
    async_mock_service,
)

from custom_components.gustl.const import (
    DOMAIN,
    EVENT_COOKING_FINISHED,
    EVENT_COOKING_STEP,
    ConfKey,
)
from homeassistant.components.timer_list import DATA_COMPONENT
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError

TIMERS = "timer_list.gustl_kochtimer"
SENSOR = "sensor.gustl_kochmodus"


@pytest.fixture(autouse=True)
def _freeze(freezer: FrozenDateTimeFactory) -> None:
    freezer.move_to("2026-12-07T17:00:00+01:00")


async def _call(hass: HomeAssistant, service: str, data: dict | None = None):
    return await hass.services.async_call(
        DOMAIN, service, data or {}, blocking=True, return_response=True
    )


async def _recipe(hass: HomeAssistant, steps: list[str] | None = None) -> str:
    result = await _call(
        hass,
        "create_recipe",
        {
            "name": "Ofengemüse",
            "servings": 2,
            "ingredients": ["1 kg Kartoffeln", "2 EL Öl"],
            "steps": steps
            if steps is not None
            else [
                "Ofen auf 200 °C vorheizen.",
                "Kartoffeln 25 Minuten backen.",
                "Servieren.",
            ],
        },
    )
    return result["recipe"]["id"]


async def test_cooking_flow(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    recipe_id = await _recipe(hass)
    await _call(
        hass,
        "set_meal",
        {"date": "2026-12-07", "slot": "dinner", "recipe_id": recipe_id, "servings": 3},
    )
    steps = async_capture_events(hass, EVENT_COOKING_STEP)
    finished = async_capture_events(hass, EVENT_COOKING_FINISHED)
    assert hass.states.get(SENSOR).state == "idle"

    # Without arguments the next planned meal is cooked.
    result = await _call(hass, "start_cooking")
    cooking = result["cooking"]
    assert cooking["recipe"] == "Ofengemüse"
    assert cooking["servings"] == 3
    assert cooking["ingredients"][0] == "1,5 kg Kartoffeln"
    assert steps[-1].data["temperature_c"] == 200
    state = hass.states.get(SENSOR)
    assert state.state == "cooking"
    assert state.attributes["step"] == 1
    assert state.attributes["total_steps"] == 3

    result = await _call(hass, "cooking_step")
    assert result["cooking"]["step"] == 2
    assert steps[-1].data["duration_s"] == 1500

    timer = await _call(hass, "start_cooking_timer")
    entity = hass.data[DATA_COMPONENT].get_entity(TIMERS)
    assert [t.timer_id for t in entity.timers] == [timer["timer_id"]]
    assert entity.timers[0].name == "Ofengemüse – 2"
    assert entity.timers[0].created_duration == timedelta(minutes=25)
    assert hass.states.get(TIMERS).state == "1"
    overview = init_integration.runtime_data.cooking.as_dict()
    assert overview["steps"][1]["timer_id"] == timer["timer_id"]

    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "start_cooking_timer", {"step": 3})
    assert err.value.translation_key == "step_has_no_time"
    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "start_cooking_timer", {"step": 9})
    assert err.value.translation_key == "invalid_step"

    for data, expected in (
        ({"action": "last"}, 3),
        ({"action": "next"}, 3),
        ({"action": "previous"}, 2),
        ({"action": "first"}, 1),
        ({"step": 3}, 3),
        ({"step": 30}, 3),
    ):
        result = await _call(hass, "cooking_step", data)
        assert result["cooking"]["step"] == expected
    assert len(steps) == 6  # unchanged steps fire no event

    await hass.services.async_call(DOMAIN, "finish_cooking", {}, blocking=True)
    assert hass.states.get(SENSOR).state == "idle"
    assert finished[0].data["cooked"] is True
    data = init_integration.runtime_data
    assert data.recipes.get(recipe_id).last_cooked_at is not None
    meal = data.plan.find(date(2026, 12, 7), "dinner")
    assert meal.status == "cooked"

    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "cooking_step")
    assert err.value.translation_key == "not_cooking"


async def test_start_cooking_variants(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "start_cooking")
    assert err.value.translation_key == "nothing_to_cook"

    recipe_id = await _recipe(hass)
    await _call(
        hass,
        "set_meal",
        {"date": "2026-12-08", "slot": "lunch", "recipe_id": recipe_id,
         "cook_double": True},
    )  # fmt: skip
    result = await _call(hass, "start_cooking", {"date": "2026-12-08", "slot": "lunch"})
    assert result["cooking"]["servings"] == 4  # household of 2, cooked double
    assert result["cooking"]["meal_uid"] is not None

    result = await _call(hass, "start_cooking", {"recipe_id": recipe_id, "servings": 1})
    assert result["cooking"]["servings"] == 1
    assert result["cooking"]["meal_uid"] is None
    await hass.services.async_call(
        DOMAIN, "finish_cooking", {"cooked": False}, blocking=True
    )
    data = init_integration.runtime_data
    assert data.recipes.get(recipe_id).last_cooked_at is None

    empty = await _recipe(hass, steps=[])
    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "start_cooking", {"recipe_id": empty})
    assert err.value.translation_key == "recipe_has_no_steps"


async def test_step_script(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    calls = async_mock_service(hass, "script", "turn_on")
    hass.config_entries.async_update_entry(
        init_integration,
        options={**init_integration.options, ConfKey.STEP_SCRIPT: "script.ofen"},
    )
    await hass.config_entries.async_reload(init_integration.entry_id)
    recipe_id = await _recipe(hass)
    await _call(hass, "start_cooking", {"recipe_id": recipe_id})
    await hass.async_block_till_done()
    assert calls[0].data["entity_id"] == "script.ofen"
    assert calls[0].data["variables"]["temperature_c"] == 200
    assert calls[0].data["variables"]["step"] == 1


async def test_step_script_errors_are_logged(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    caplog: pytest.LogCaptureFixture,
) -> None:
    # The script integration is not set up, so the call fails.
    hass.config_entries.async_update_entry(
        init_integration,
        options={**init_integration.options, ConfKey.STEP_SCRIPT: "script.ofen"},
    )
    await hass.config_entries.async_reload(init_integration.entry_id)
    recipe_id = await _recipe(hass)
    await _call(hass, "start_cooking", {"recipe_id": recipe_id})
    assert "Could not run step script script.ofen" in caplog.text


async def test_timer_without_timer_list(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    cooking = init_integration.runtime_data.cooking
    recipe = init_integration.runtime_data.recipes.get(await _recipe(hass))
    await cooking.async_start(recipe)
    await cooking.async_move(1)
    cooking.timer_list = None
    with pytest.raises(HomeAssistantError) as err:
        await cooking.async_start_timer()
    assert err.value.translation_key == "no_timer_list"
