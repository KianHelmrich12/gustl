"""Sensors: cooking mode, next meal and food that expires soon."""

from __future__ import annotations

from datetime import datetime
from typing import Any, override

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import dt as dt_util

from .data import GustlConfigEntry
from .entity import GustlEntity
from .models import MealPlanEntry
from .planning import next_meal

PARALLEL_UPDATES = 0

COOKING_IDLE = "idle"
COOKING_ACTIVE = "cooking"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GustlConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors."""
    async_add_entities(
        [
            GustlCookingSensor(entry),
            GustlNextMealSensor(entry),
            GustlExpiringSensor(entry),
        ]
    )


class GustlCookingSensor(GustlEntity, SensorEntity):
    """What is being cooked, and the current step."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options: list[str] | None = [COOKING_IDLE, COOKING_ACTIVE]  # noqa: RUF012
    _unrecorded_attributes = frozenset({"ingredients", "steps", "text"})

    def __init__(self, entry: GustlConfigEntry) -> None:
        """Initialize."""
        super().__init__(entry, "cooking")

    @override
    async def async_added_to_hass(self) -> None:
        """Follow cooking mode."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self._data.cooking.async_add_listener(self.async_write_ha_state)
        )

    @property
    @override
    def native_value(self) -> str:
        """Return whether something is being cooked."""
        return COOKING_ACTIVE if self._data.cooking.session else COOKING_IDLE

    @property
    @override
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the recipe and the current step."""
        state = self._data.cooking.as_dict()
        if not state["active"]:
            return {}
        step = state["steps"][state["step"] - 1]
        return {
            "recipe": state["recipe"],
            "recipe_id": state["recipe_id"],
            "servings": state["servings"],
            "step": state["step"],
            "total_steps": state["total_steps"],
            "text": step["text"],
            "duration_s": step["duration_s"],
            "temperature_c": step["temperature_c"],
            "ingredients": state["ingredients"],
        }


class GustlNextMealSensor(GustlEntity, SensorEntity):
    """The next planned meal."""

    def __init__(self, entry: GustlConfigEntry) -> None:
        """Initialize."""
        super().__init__(entry, "next_meal")
        self._meal: tuple[MealPlanEntry, datetime] | None = None

    @override
    async def async_added_to_hass(self) -> None:
        """Follow the plan and the clock."""
        await super().async_added_to_hass()
        self.async_on_remove(self._data.plan.async_add_listener(self._refresh))
        self.async_on_remove(
            async_track_time_change(
                self.hass, self._tick, minute=[0, 15, 30, 45], second=0
            )
        )
        self._update()

    @callback
    def _tick(self, now: datetime) -> None:
        self._refresh()

    @callback
    def _refresh(self) -> None:
        self._update()
        self.async_write_ha_state()

    def _update(self) -> None:
        self._meal = next_meal(self._data, dt_util.now())

    @property
    @override
    def native_value(self) -> str | None:
        """Return the title of the next meal."""
        return self._meal[0].title if self._meal else None

    @property
    @override
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return when the meal is and which recipe it uses."""
        if self._meal is None:
            return {}
        entry, start = self._meal
        return {
            "date": entry.day.isoformat(),
            "slot": entry.slot,
            "start": start.isoformat(),
            "recipe_id": entry.recipe_id,
            "leftovers": entry.leftovers_from is not None,
            "uid": entry.uid,
        }


class GustlExpiringSensor(GustlEntity, SensorEntity):
    """Number of pantry items that expire soon."""

    _unrecorded_attributes = frozenset({"items"})

    def __init__(self, entry: GustlConfigEntry) -> None:
        """Initialize."""
        super().__init__(entry, "expiring")

    @override
    async def async_added_to_hass(self) -> None:
        """Follow the pantry and the date."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self._data.pantry.async_add_listener(self.async_write_ha_state)
        )
        self.async_on_remove(
            async_track_time_change(
                self.hass, self._midnight, hour=0, minute=0, second=1
            )
        )

    @callback
    def _midnight(self, now: datetime) -> None:
        self.async_write_ha_state()

    def _items(self) -> list[dict[str, Any]]:
        today = dt_util.now().date()
        return [
            {"summary": item.summary, "due": item.due.isoformat() if item.due else None}
            for item in self._data.pantry.expiring(
                today, self._data.settings.expiry_days
            )
        ]

    @property
    @override
    def native_value(self) -> int:
        """Return how many items expire soon."""
        return len(self._items())

    @property
    @override
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the items."""
        return {"items": self._items()}
