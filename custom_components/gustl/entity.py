"""Base entity of Gustl."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity import Entity

from .const import DOMAIN
from .data import GustlConfigEntry


class GustlEntity(Entity):
    """An entity of the Gustl service device."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, entry: GustlConfigEntry, key: str) -> None:
        """Initialize."""
        self._entry = entry
        self._data = entry.runtime_data
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Gustl",
            entry_type=DeviceEntryType.SERVICE,
        )
