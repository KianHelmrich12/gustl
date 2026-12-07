"""Triggers of Gustl: cooking mode, upcoming meals and expiring pantry items.

All triggers are option-only (no target). They read the loaded Gustl entry when
they fire, so they keep working across reloads of the integration.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date, datetime, time, timedelta
from typing import Any, cast, override

import probatio

from homeassistant.const import CONF_OPTIONS
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.trigger import (
    Trigger,
    TriggerActionRunner,
    TriggerConfig,
    TriggerNotTriggeredReporter,
)
from homeassistant.helpers.typing import ConfigType
from homeassistant.util import dt as dt_util

from .const import (
    DOMAIN,
    EVENT_COOKING_FINISHED,
    EVENT_COOKING_STARTED,
    EVENT_COOKING_STEP,
    Slot,
)
from .data import GustlConfigEntry, GustlData
from .models import MealStatus

ANY = "any"
CONF_SLOT = "slot"
CONF_MINUTES = "minutes"
CONF_DAYS = "days"
CONF_TIME = "time"
CONF_RESULT = "result"

SLOT_CHOICES = [ANY, *(s.value for s in Slot)]
RESULT_CHOICES = [ANY, "cooked", "cancelled"]


def gustl_data(hass: HomeAssistant) -> GustlData | None:
    """Return the data of the loaded Gustl entry, if any."""
    entries: list[GustlConfigEntry] = hass.config_entries.async_loaded_entries(DOMAIN)
    return entries[0].runtime_data if entries else None


def _schema(options: dict[Any, Any]) -> probatio.Schema:
    return probatio.Schema({probatio.Required(CONF_OPTIONS, default=dict): options})


class _OptionTrigger(Trigger):
    """A trigger configured by options only."""

    _schema = _schema({})

    @override
    @classmethod
    async def async_validate_config(
        cls, hass: HomeAssistant, config: ConfigType
    ) -> ConfigType:
        """Validate config."""
        return cast(ConfigType, cls._schema(config))

    def __init__(self, hass: HomeAssistant, config: TriggerConfig) -> None:
        """Initialize the trigger."""
        super().__init__(hass, config)
        self._options: dict[str, Any] = config.options or {}


class _BusTrigger(_OptionTrigger):
    """Fire on a Gustl event of the event bus."""

    _event_type: str
    _description: str

    def _matches(self, data: Mapping[str, Any]) -> bool:
        return True

    @override
    async def async_attach_runner(
        self,
        run_action: TriggerActionRunner,
        did_not_trigger: TriggerNotTriggeredReporter | None = None,
    ) -> CALLBACK_TYPE:
        """Attach the trigger to an action runner."""

        @callback
        def handle(event: Event) -> None:
            if self._matches(event.data):
                run_action(dict(event.data), self._description, event.context)

        return self._hass.bus.async_listen(self._event_type, handle)


class CookingStartedTrigger(_BusTrigger):
    """Cooking mode was started."""

    _event_type = EVENT_COOKING_STARTED
    _description = "cooking started"


class CookingStepTrigger(_BusTrigger):
    """Cooking mode moved to a step."""

    _event_type = EVENT_COOKING_STEP
    _description = "cooking step"


class CookingFinishedTrigger(_BusTrigger):
    """Cooking mode ended."""

    _event_type = EVENT_COOKING_FINISHED
    _description = "cooking finished"
    _schema = _schema(
        {probatio.Optional(CONF_RESULT, default=ANY): probatio.In(RESULT_CHOICES)}
    )

    def _matches(self, data: Mapping[str, Any]) -> bool:
        result: str = self._options[CONF_RESULT]
        if result == ANY:
            return True
        return bool(data.get("cooked")) == (result == "cooked")


def meal_variables(
    data: GustlData, day: date, slot: Slot, start: datetime
) -> dict[str, Any] | None:
    """Return trigger variables for the planned meal in a slot, if there is one."""
    for meal in data.plan.between(day, day):
        if meal.slot == slot.value and meal.status == MealStatus.PLANNED:
            return {
                "meal": meal.to_dict(),
                "title": meal.title,
                "recipe_id": meal.recipe_id,
                "slot": slot.value,
                "start": start.isoformat(),
            }
    return None


class MealStartsSoonTrigger(_OptionTrigger):
    """A planned meal starts in a given number of minutes."""

    _schema = _schema(
        {
            probatio.Optional(CONF_SLOT, default=ANY): probatio.In(SLOT_CHOICES),
            probatio.Optional(CONF_MINUTES, default=60): probatio.All(
                probatio.Coerce(int), probatio.Range(min=0, max=1440)
            ),
        }
    )

    def _check(self, now: datetime) -> list[dict[str, Any]]:
        """Return the variables of every meal that starts ``minutes`` from now."""
        if (data := gustl_data(self._hass)) is None:
            return []
        target = (now + timedelta(minutes=self._options[CONF_MINUTES])).replace(
            second=0, microsecond=0
        )
        wanted = self._options[CONF_SLOT]
        found = []
        for slot in Slot:
            if wanted not in (ANY, slot.value):
                continue
            start = datetime.combine(
                target.date(), data.settings.slot_times[slot], tzinfo=target.tzinfo
            )
            if start != target:
                continue
            if (variables := meal_variables(data, target.date(), slot, start)) is None:
                continue
            found.append(variables)
        return found

    @override
    async def async_attach_runner(
        self,
        run_action: TriggerActionRunner,
        did_not_trigger: TriggerNotTriggeredReporter | None = None,
    ) -> CALLBACK_TYPE:
        """Attach the trigger to an action runner."""

        @callback
        def tick(now: datetime) -> None:
            for variables in self._check(dt_util.as_local(now)):
                run_action(variables, f"{variables['title']} starts soon")

        return async_track_time_change(self._hass, tick, second=0)


class PantryItemExpiringTrigger(_OptionTrigger):
    """A pantry item reaches its best-before date in a given number of days."""

    _schema = _schema(
        {
            probatio.Optional(CONF_DAYS, default=1): probatio.All(
                probatio.Coerce(int), probatio.Range(min=0, max=60)
            ),
            probatio.Optional(CONF_TIME, default=time(8, 0)): cv.time,
        }
    )

    def _check(self, today: date) -> list[dict[str, Any]]:
        """Return the variables of every open item due ``days`` after today."""
        if (data := gustl_data(self._hass)) is None:
            return []
        due = today + timedelta(days=self._options[CONF_DAYS])
        return [
            {"item": item.to_dict(), "summary": item.summary, "due": due.isoformat()}
            for item in data.pantry.open_items()
            if item.due == due
        ]

    @override
    async def async_attach_runner(
        self,
        run_action: TriggerActionRunner,
        did_not_trigger: TriggerNotTriggeredReporter | None = None,
    ) -> CALLBACK_TYPE:
        """Attach the trigger to an action runner."""
        at: time = self._options[CONF_TIME]

        @callback
        def tick(now: datetime) -> None:
            for variables in self._check(dt_util.as_local(now).date()):
                run_action(variables, f"{variables['summary']} expires")

        return async_track_time_change(
            self._hass, tick, hour=at.hour, minute=at.minute, second=at.second
        )


TRIGGERS: dict[str, type[Trigger]] = {
    "cooking_started": CookingStartedTrigger,
    "cooking_step": CookingStepTrigger,
    "cooking_finished": CookingFinishedTrigger,
    "meal_starts_soon": MealStartsSoonTrigger,
    "pantry_item_expiring": PantryItemExpiringTrigger,
}


async def async_get_triggers(hass: HomeAssistant) -> dict[str, type[Trigger]]:
    """Return the triggers of Gustl."""
    return TRIGGERS
