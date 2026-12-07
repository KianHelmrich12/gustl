"""Diagnostics for Gustl."""

from __future__ import annotations

from datetime import date
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from .const import ConfKey
from .data import GustlConfigEntry

# Intolerances and dislikes are personal (health) data.
TO_REDACT = {ConfKey.EXCLUSIONS, ConfKey.DISLIKES}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: GustlConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    data = entry.runtime_data
    recipes = data.recipes.recipes
    return {
        "options": async_redact_data(dict(entry.options), TO_REDACT),
        "recipes": {
            "count": len(recipes),
            "by_origin": _count(r.source.origin.value for r in recipes),
            "without_ingredients": sum(1 for r in recipes if not r.ingredients),
            "without_steps": sum(1 for r in recipes if not r.steps),
        },
        "plan": {"entries": len(data.plan.between(date.min, date.max))},
        "shopping": {
            "items": len(data.shopping.items),
            "open": len(data.shopping.open_items()),
        },
    }


def _count(values: Any) -> dict[str, int]:
    result: dict[str, int] = {}
    for value in values:
        result[value] = result.get(value, 0) + 1
    return result
