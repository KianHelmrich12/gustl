"""Config and options flow for Gustl."""

from __future__ import annotations

from typing import Any, override

import probatio

from homeassistant.config_entries import (
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.core import callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers.selector import (
    BooleanSelector,
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TimeSelector,
)

from .const import (
    DEFAULT_EXPIRY_DAYS,
    DEFAULT_HOUSEHOLD_SIZE,
    DEFAULT_MEAL_DURATION,
    DEFAULT_NO_REPEAT_DAYS,
    DEFAULT_SLOT_TIMES,
    DEFAULT_SLOTS,
    DEFAULT_WEEKDAY_MINUTES,
    DEFAULT_WEEKEND_MINUTES,
    DOMAIN,
    SLOT_TIME_KEYS,
    SUPPORTED_LANGUAGES,
    ConfKey,
    Diet,
    Slot,
)
from .data import GustlConfigEntry

SECTION_HOUSEHOLD = "household"
SECTION_PLANNING = "planning"
SECTION_KITCHEN = "kitchen"
SECTION_AI = "ai"


def _number(minimum: int, maximum: int, step: int = 1) -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(
            min=minimum, max=maximum, step=step, mode=NumberSelectorMode.BOX
        )
    )


def _select(options: list[str], key: str, *, multiple: bool = False) -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=options,
            translation_key=key,
            multiple=multiple,
            mode=SelectSelectorMode.LIST if multiple else SelectSelectorMode.DROPDOWN,
        )
    )


_TAGS = TextSelector(TextSelectorConfig(multiple=True))


def _household_schema(defaults: dict[str, Any]) -> dict[Any, Any]:
    return {
        probatio.Required(
            ConfKey.HOUSEHOLD_SIZE,
            default=defaults.get(ConfKey.HOUSEHOLD_SIZE, DEFAULT_HOUSEHOLD_SIZE),
        ): _number(1, 20),
        probatio.Required(
            ConfKey.LANGUAGE, default=defaults.get(ConfKey.LANGUAGE, "de")
        ): _select(SUPPORTED_LANGUAGES, "language"),
        probatio.Required(
            ConfKey.DIET, default=defaults.get(ConfKey.DIET, Diet.OMNIVORE.value)
        ): _select([d.value for d in Diet], "diet"),
        probatio.Optional(
            ConfKey.EXCLUSIONS, default=list(defaults.get(ConfKey.EXCLUSIONS, []))
        ): _TAGS,
        probatio.Optional(
            ConfKey.DISLIKES, default=list(defaults.get(ConfKey.DISLIKES, []))
        ): _TAGS,
    }


def _planning_schema(defaults: dict[str, Any]) -> dict[Any, Any]:
    schema: dict[Any, Any] = {
        probatio.Required(
            ConfKey.SLOTS, default=list(defaults.get(ConfKey.SLOTS, DEFAULT_SLOTS))
        ): _select([s.value for s in Slot], "slot", multiple=True),
    }
    for slot, key in SLOT_TIME_KEYS.items():
        schema[
            probatio.Required(
                key, default=defaults.get(key, DEFAULT_SLOT_TIMES[slot].isoformat())
            )
        ] = TimeSelector()
    schema.update(
        {
            probatio.Required(
                ConfKey.MEAL_DURATION,
                default=defaults.get(ConfKey.MEAL_DURATION, DEFAULT_MEAL_DURATION),
            ): _number(10, 240, 5),
            probatio.Required(
                ConfKey.NO_REPEAT_DAYS,
                default=defaults.get(ConfKey.NO_REPEAT_DAYS, DEFAULT_NO_REPEAT_DAYS),
            ): _number(0, 60),
            probatio.Required(
                ConfKey.WEEKDAY_MINUTES,
                default=defaults.get(ConfKey.WEEKDAY_MINUTES, DEFAULT_WEEKDAY_MINUTES),
            ): _number(5, 480, 5),
            probatio.Required(
                ConfKey.WEEKEND_MINUTES,
                default=defaults.get(ConfKey.WEEKEND_MINUTES, DEFAULT_WEEKEND_MINUTES),
            ): _number(5, 480, 5),
            probatio.Optional(
                ConfKey.BUSY_CALENDARS,
                default=defaults.get(ConfKey.BUSY_CALENDARS, []),
            ): EntitySelector(EntitySelectorConfig(domain="calendar", multiple=True)),
        }
    )
    return schema


def _kitchen_schema(defaults: dict[str, Any]) -> dict[Any, Any]:
    script_key = (
        probatio.Optional(
            ConfKey.STEP_SCRIPT,
            description={"suggested_value": defaults[ConfKey.STEP_SCRIPT]},
        )
        if defaults.get(ConfKey.STEP_SCRIPT)
        else probatio.Optional(ConfKey.STEP_SCRIPT)
    )
    return {
        script_key: EntitySelector(EntitySelectorConfig(domain="script")),
        probatio.Required(
            ConfKey.SHOPPING_TO_PANTRY,
            default=defaults.get(ConfKey.SHOPPING_TO_PANTRY, True),
        ): BooleanSelector(),
        probatio.Required(
            ConfKey.CONSUME_PANTRY,
            default=defaults.get(ConfKey.CONSUME_PANTRY, False),
        ): BooleanSelector(),
        probatio.Required(
            ConfKey.EXPIRY_DAYS,
            default=defaults.get(ConfKey.EXPIRY_DAYS, DEFAULT_EXPIRY_DAYS),
        ): _number(0, 30),
    }


def _ai_schema(defaults: dict[str, Any]) -> dict[Any, Any]:
    entity_key = (
        probatio.Optional(
            ConfKey.AI_TASK_ENTITY,
            description={"suggested_value": defaults[ConfKey.AI_TASK_ENTITY]},
        )
        if defaults.get(ConfKey.AI_TASK_ENTITY)
        else probatio.Optional(ConfKey.AI_TASK_ENTITY)
    )
    return {
        entity_key: EntitySelector(EntitySelectorConfig(domain="ai_task")),
        probatio.Required(
            ConfKey.LLM_TOOLS, default=defaults.get(ConfKey.LLM_TOOLS, True)
        ): BooleanSelector(),
    }


def _flatten(user_input: dict[str, Any]) -> dict[str, Any]:
    """Merge the form sections into one flat options dict."""
    result: dict[str, Any] = {}
    for key, value in user_input.items():
        if isinstance(value, dict):
            result.update(value)
        else:
            result[key] = value
    result[ConfKey.HOUSEHOLD_SIZE] = int(
        result.get(ConfKey.HOUSEHOLD_SIZE, DEFAULT_HOUSEHOLD_SIZE)
    )
    for key in (
        ConfKey.MEAL_DURATION,
        ConfKey.NO_REPEAT_DAYS,
        ConfKey.WEEKDAY_MINUTES,
        ConfKey.WEEKEND_MINUTES,
        ConfKey.EXPIRY_DAYS,
    ):
        if key in result:
            result[key] = int(result[key])
    for key in (ConfKey.EXCLUSIONS, ConfKey.DISLIKES):
        if key in result:
            result[key] = [v.strip() for v in result[key] if v and v.strip()]
    return result


class GustlConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up Gustl for a household."""

    VERSION = 1

    @staticmethod
    @callback
    @override
    def async_get_options_flow(config_entry: GustlConfigEntry) -> GustlOptionsFlow:
        """Return the options flow."""
        return GustlOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the basic household settings."""
        if user_input is not None:
            return self.async_create_entry(
                title="Gustl", data={}, options=_flatten(user_input)
            )

        defaults = {
            ConfKey.LANGUAGE: "de"
            if self.hass.config.language.startswith("de")
            else "en"
        }
        schema = {
            probatio.Required(
                ConfKey.HOUSEHOLD_SIZE, default=DEFAULT_HOUSEHOLD_SIZE
            ): _number(1, 20),
            probatio.Required(
                ConfKey.LANGUAGE, default=defaults[ConfKey.LANGUAGE]
            ): _select(SUPPORTED_LANGUAGES, "language"),
            probatio.Required(ConfKey.DIET, default=Diet.OMNIVORE.value): _select(
                [d.value for d in Diet], "diet"
            ),
            probatio.Required(ConfKey.SLOTS, default=list(DEFAULT_SLOTS)): _select(
                [s.value for s in Slot], "slot", multiple=True
            ),
        }
        return self.async_show_form(step_id="user", data_schema=probatio.Schema(schema))


class GustlOptionsFlow(OptionsFlowWithReload):
    """Change the household settings."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show all settings, grouped in sections."""
        errors: dict[str, str] = {}
        current = dict(self.config_entry.options)
        if user_input is not None:
            options = _flatten(user_input)
            if not options.get(ConfKey.SLOTS):
                errors["base"] = "no_slots"
            else:
                return self.async_create_entry(data=options)
            current.update(options)

        schema = probatio.Schema(
            {
                probatio.Required(SECTION_HOUSEHOLD): section(
                    probatio.Schema(_household_schema(current)), {"collapsed": False}
                ),
                probatio.Required(SECTION_PLANNING): section(
                    probatio.Schema(_planning_schema(current)), {"collapsed": True}
                ),
                probatio.Required(SECTION_KITCHEN): section(
                    probatio.Schema(_kitchen_schema(current)), {"collapsed": True}
                ),
                probatio.Required(SECTION_AI): section(
                    probatio.Schema(_ai_schema(current)), {"collapsed": True}
                ),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
