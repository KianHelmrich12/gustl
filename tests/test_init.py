"""Tests for setup, unload and diagnostics."""

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.components.diagnostics import get_diagnostics_for_config_entry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.gustl.const import DOMAIN
from custom_components.gustl.models import Recipe
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.setup import async_setup_component


async def test_setup_and_unload(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    entry = init_integration
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get("calendar.gustl_essensplan") is not None
    assert hass.states.get("todo.gustl_einkaufsliste") is not None

    device = dr.async_get(hass).async_get_device_by_identifier(
        (DOMAIN, entry.entry_id), entry.entry_id
    )
    assert device is not None
    assert device.entry_type is dr.DeviceEntryType.SERVICE
    entities = er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    assert {e.translation_key for e in entities} == {"meal_plan", "shopping_list"}

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_data_survives_reload(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    entry = init_integration
    entry.runtime_data.recipes.async_save(Recipe(name="Dal"))
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert [r.name for r in entry.runtime_data.recipes.recipes] == ["Dal"]


async def test_diagnostics(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    init_integration: MockConfigEntry,
) -> None:
    assert await async_setup_component(hass, "diagnostics", {})
    init_integration.runtime_data.recipes.async_save(Recipe(name="Dal"))
    result = await get_diagnostics_for_config_entry(hass, hass_client, init_integration)
    assert result["options"]["exclusions"] == "**REDACTED**"
    assert result["recipes"]["count"] == 1
    assert result["recipes"]["by_origin"] == {"manual": 1}
    assert result["shopping"] == {"items": 0, "open": 0}
