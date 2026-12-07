"""Tests for setup, unload and diagnostics."""

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.components.diagnostics import get_diagnostics_for_config_entry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.gustl.const import DOMAIN, ConfKey
from custom_components.gustl.models import Recipe
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import (
    device_registry as dr,
    entity_registry as er,
    issue_registry as ir,
)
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
    assert {e.entity_id for e in entities} == {
        "calendar.gustl_essensplan",
        "todo.gustl_einkaufsliste",
        "todo.gustl_vorrat",
        "timer_list.gustl_kochtimer",
        "sensor.gustl_kochmodus",
        "sensor.gustl_nachste_mahlzeit",
        "sensor.gustl_bald_ablaufend",
    }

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


async def test_ai_entity_repair_issue(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    issue_registry: ir.IssueRegistry,
) -> None:
    config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        config_entry,
        options={**config_entry.options, ConfKey.AI_TASK_ENTITY: "ai_task.gone"},
    )
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    issue_id = f"ai_task_entity_missing_{config_entry.entry_id}"
    issue = issue_registry.async_get_issue(DOMAIN, issue_id)
    assert issue is not None
    assert issue.translation_placeholders == {"entity_id": "ai_task.gone"}
    assert issue.config_entry_id == config_entry.entry_id

    hass.states.async_set("ai_task.gone", "unknown")
    await hass.config_entries.async_reload(config_entry.entry_id)
    await hass.async_block_till_done()
    assert issue_registry.async_get_issue(DOMAIN, issue_id) is None
