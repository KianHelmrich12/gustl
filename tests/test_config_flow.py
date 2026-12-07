"""Tests for the config and options flow."""

from pytest_homeassistant.common import MockConfigEntry

from custom_components.gustl.const import DOMAIN, ConfKey
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType


async def test_user_flow(hass: HomeAssistant) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            ConfKey.HOUSEHOLD_SIZE: 3.0,
            ConfKey.LANGUAGE: "de",
            ConfKey.DIET: "vegetarian",
            ConfKey.SLOTS: ["dinner"],
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Gustl"
    assert result["data"] == {}
    assert result["options"] == {
        ConfKey.HOUSEHOLD_SIZE: 3,
        ConfKey.LANGUAGE: "de",
        ConfKey.DIET: "vegetarian",
        ConfKey.SLOTS: ["dinner"],
    }


async def test_single_instance(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    config_entry.add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"


async def test_options_flow(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    entry = init_integration
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "init"

    user_input = {
        "household": {
            ConfKey.HOUSEHOLD_SIZE: 4,
            ConfKey.LANGUAGE: "en",
            ConfKey.DIET: "vegan",
            ConfKey.EXCLUSIONS: ["Erdnüsse", " ", "Sellerie "],
            ConfKey.DISLIKES: ["Rosinen"],
        },
        "planning": {
            ConfKey.SLOTS: [],
            ConfKey.BREAKFAST_TIME: "07:00:00",
            ConfKey.LUNCH_TIME: "12:00:00",
            ConfKey.DINNER_TIME: "19:00:00",
            ConfKey.MEAL_DURATION: 60,
            ConfKey.NO_REPEAT_DAYS: 10,
            ConfKey.WEEKDAY_MINUTES: 30,
            ConfKey.WEEKEND_MINUTES: 120,
        },
        "kitchen": {
            ConfKey.STEP_SCRIPT: "script.ofen_vorheizen",
            ConfKey.SHOPPING_TO_PANTRY: False,
            ConfKey.EXPIRY_DAYS: 5.0,
        },
        "ai": {ConfKey.LLM_TOOLS: False},
    }
    # At least one slot is required.
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "no_slots"}

    user_input["planning"][ConfKey.SLOTS] = ["breakfast", "dinner"]
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()

    assert entry.options[ConfKey.EXCLUSIONS] == ["Erdnüsse", "Sellerie"]
    assert entry.options[ConfKey.MEAL_DURATION] == 60
    settings = entry.runtime_data.settings
    assert settings.household_size == 4
    assert settings.language == "en"
    assert settings.slots[0].value == "breakfast"
    assert settings.slot_times[settings.slots[1]].hour == 19
    assert settings.llm_tools is False
    assert settings.step_script == "script.ofen_vorheizen"
    assert settings.shopping_to_pantry is False
    assert settings.expiry_days == 5


async def test_options_flow_shows_ai_entity(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        config_entry,
        options={
            **config_entry.options,
            ConfKey.AI_TASK_ENTITY: "ai_task.test",
            ConfKey.STEP_SCRIPT: "script.test",
        },
    )
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    result = await hass.config_entries.options.async_init(config_entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    assert config_entry.runtime_data.settings.ai_task_entity == "ai_task.test"
