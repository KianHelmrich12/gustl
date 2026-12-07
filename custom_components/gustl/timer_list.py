"""Cooking timers as a timer list."""

from __future__ import annotations

from typing import override

from homeassistant.components.timer_list import InMemoryTimerListEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .data import GustlConfigEntry
from .entity import GustlEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GustlConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the cooking timers."""
    async_add_entities([GustlCookingTimers(entry)])


class GustlCookingTimers(GustlEntity, InMemoryTimerListEntity):
    """Timers started from cooking mode, by voice or in the panel.

    Timers are kept in memory, so they end with a restart.
    """

    def __init__(self, entry: GustlConfigEntry) -> None:
        """Initialize."""
        InMemoryTimerListEntity.__init__(self)
        GustlEntity.__init__(self, entry, "cooking_timers")

    @override
    async def async_added_to_hass(self) -> None:
        """Make the timers available to cooking mode."""
        await super().async_added_to_hass()
        self._data.cooking.timer_list = self

    @override
    async def async_will_remove_from_hass(self) -> None:
        """Detach from cooking mode."""
        self._data.cooking.timer_list = None
        await super().async_will_remove_from_hass()
