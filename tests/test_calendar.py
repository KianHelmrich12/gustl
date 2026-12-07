"""Tests for the meal plan calendar."""

from datetime import date, datetime

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.gustl.models import MealPlanEntry, Recipe
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError

ENTITY = "calendar.gustl_essensplan"


@pytest.fixture(autouse=True)
def _freeze(freezer: FrozenDateTimeFactory) -> None:
    freezer.move_to("2026-12-07T10:00:00+01:00")


async def _events(hass: HomeAssistant, start: str, end: str) -> list[dict]:
    result = await hass.services.async_call(
        "calendar",
        "get_events",
        {"entity_id": ENTITY, "start_date_time": start, "end_date_time": end},
        blocking=True,
        return_response=True,
    )
    return result[ENTITY]["events"]


async def test_state_and_events(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    data = init_integration.runtime_data
    recipe = data.recipes.async_save(Recipe(name="Dal"))
    data.plan.async_save(
        MealPlanEntry(
            day=date(2026, 12, 7),
            slot="dinner",
            title="Dal",
            recipe_id=recipe.id,
            note="Mit Reis",
        )
    )
    data.plan.async_save(
        MealPlanEntry(
            day=date(2026, 12, 8), slot="lunch", title="Reste", leftovers_from="x"
        )
    )
    data.plan.async_save(
        MealPlanEntry(
            day=date(2026, 12, 9), slot="dinner", title="Pizza", cook_double=True
        )
    )
    await hass.async_block_till_done()

    state = hass.states.get(ENTITY)
    assert state.state == "off"
    assert state.attributes["message"] == "Dal"
    assert state.attributes["start_time"] == "2026-12-07 18:30:00"
    assert state.attributes["end_time"] == "2026-12-07 19:15:00"
    assert state.attributes["description"] == "Mit Reis\nPortionen: 2"

    events = await _events(
        hass, "2026-12-07T00:00:00+01:00", "2026-12-10T00:00:00+01:00"
    )
    assert [e["summary"] for e in events] == ["Dal", "Reste", "Pizza"]
    assert events[1]["start"] == "2026-12-08T12:30:00+01:00"
    assert events[1]["description"] == "Reste"
    assert events[2]["description"] == "Doppelte Menge kochen (Reste für später)"

    # Only events that overlap the window are returned.
    events = await _events(
        hass, "2026-12-07T19:30:00+01:00", "2026-12-08T12:00:00+01:00"
    )
    assert events == []


async def test_state_when_meal_is_on(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    init_integration.runtime_data.plan.async_save(
        MealPlanEntry(day=date(2026, 12, 7), slot="lunch", title="Suppe")
    )
    freezer.move_to("2026-12-07T12:40:00+01:00")
    # The calendar component refreshes the state on its own schedule; write it now.
    hass.data["calendar"].get_entity(ENTITY).async_write_ha_state()
    await hass.async_block_till_done()
    assert hass.states.get(ENTITY).state == "on"


async def test_create_update_delete(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    data = init_integration.runtime_data
    recipe = data.recipes.async_save(Recipe(name="Linsen-Dal"))

    await hass.services.async_call(
        "calendar",
        "create_event",
        {
            "entity_id": ENTITY,
            "summary": "linsen-dal",
            "description": "Scharf",
            "start_date_time": "2026-12-08T18:00:00+01:00",
            "end_date_time": "2026-12-08T19:00:00+01:00",
        },
        blocking=True,
    )
    (entry,) = data.plan.between(date(2026, 12, 8), date(2026, 12, 8))
    assert (entry.slot, entry.recipe_id, entry.note) == ("dinner", recipe.id, "Scharf")

    # All-day events go to dinner.
    await hass.services.async_call(
        "calendar",
        "create_event",
        {
            "entity_id": ENTITY,
            "summary": "Grillen",
            "start_date": "2026-12-09",
            "end_date": "2026-12-10",
        },
        blocking=True,
    )
    assert data.plan.find(date(2026, 12, 9), "dinner").title == "Grillen"

    # Updates come from the calendar card through the entity.
    entity = hass.data["calendar"].get_entity(ENTITY)
    await entity.async_update_event(
        entry.uid,
        {
            "dtstart": date(2026, 12, 10),
            "dtend": date(2026, 12, 11),
            "summary": "Pizza",
        },
    )
    entry = data.plan.get(entry.uid)
    assert (entry.day, entry.title, entry.recipe_id, entry.note) == (
        date(2026, 12, 10),
        "Pizza",
        None,
        None,
    )

    await entity.async_delete_event(entry.uid)
    assert data.plan.find(date(2026, 12, 10), "dinner") is None
    with pytest.raises(ServiceValidationError):
        await entity.async_delete_event("missing")
    with pytest.raises(ServiceValidationError):
        await entity.async_update_event("missing", {"dtstart": date(2026, 12, 10)})


async def test_slot_by_time(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    entity = hass.data["calendar"].get_entity(ENTITY)
    await entity.async_create_event(
        dtstart=datetime.fromisoformat("2026-12-08T11:45:00+01:00"),
        dtend=datetime.fromisoformat("2026-12-08T12:45:00+01:00"),
        summary="Salat",
    )
    assert (
        init_integration.runtime_data.plan.find(date(2026, 12, 8), "lunch").title
        == "Salat"
    )
