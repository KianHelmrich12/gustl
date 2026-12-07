"""Websocket commands for the Gustl panel and cards.

Reading goes through these commands; changes go through the Gustl actions, so
they behave the same in the panel, in automations and by voice.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import probatio

from homeassistant.components import websocket_api
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers import config_validation as cv, entity_registry as er
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .data import GustlConfigEntry, GustlData
from .models import ShoppingStatus
from .recipes.aisles import DEFAULT_AISLE_ORDER
from .services import plan_response, recipe_response
from .storage import NotFoundError


@callback
def async_setup_websocket_api(hass: HomeAssistant) -> None:
    """Register the websocket commands."""
    websocket_api.async_register_command(hass, ws_overview)
    websocket_api.async_register_command(hass, ws_recipe)
    websocket_api.async_register_command(hass, ws_subscribe)


def _entry(hass: HomeAssistant) -> GustlConfigEntry | None:
    entries: list[GustlConfigEntry] = hass.config_entries.async_loaded_entries(DOMAIN)
    return entries[0] if entries else None


def _entity_ids(hass: HomeAssistant, entry: GustlConfigEntry) -> dict[str, str]:
    registry = er.async_get(hass)
    result: dict[str, str] = {}
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        if entity.translation_key:
            result[entity.translation_key] = entity.entity_id
    return result


def overview(
    hass: HomeAssistant, entry: GustlConfigEntry, start: date, end: date
) -> dict[str, Any]:
    """Return what the panel shows: settings, recipes, plan and cooking state."""
    data = entry.runtime_data
    settings = data.settings
    today = dt_util.now().date()
    return {
        "settings": {
            "language": settings.language,
            "household_size": settings.household_size,
            "slots": [s.value for s in settings.slots],
            "slot_times": {
                slot.value: value.strftime("%H:%M")
                for slot, value in settings.slot_times.items()
            },
            "diet": settings.diet.value,
        },
        "entities": _entity_ids(hass, entry),
        "recipes": sorted(
            (r.to_summary() for r in data.recipes.recipes),
            key=lambda r: str(r["name"]).casefold(),
        ),
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "meals": [plan_response(e, data) for e in data.plan.between(start, end)],
        "expiring": [
            {"summary": i.summary, "due": i.due.isoformat() if i.due else None}
            for i in data.pantry.expiring(today, settings.expiry_days)
        ],
        "cooking": data.cooking.as_dict(),
        "shopping": [
            {
                "uid": item.uid,
                "summary": item.summary,
                "aisle": item.aisle,
                "done": item.status is ShoppingStatus.COMPLETED,
                "sources": list(item.sources),
            }
            for item in data.shopping.items
        ],
        "aisles": [aisle.value for aisle in DEFAULT_AISLE_ORDER],
    }


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "gustl/overview",
        probatio.Optional("start_date"): cv.date,
        probatio.Optional("days", default=7): probatio.All(
            probatio.Coerce(int), probatio.Range(min=1, max=42)
        ),
    }
)
@callback
def ws_overview(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Return settings, recipes, the plan of a period and the cooking state."""
    if (entry := _entry(hass)) is None:
        connection.send_error(msg["id"], "not_loaded", "Gustl is not loaded")
        return
    start: date = msg.get("start_date") or dt_util.now().date()
    end = start + timedelta(days=msg["days"] - 1)
    connection.send_result(msg["id"], overview(hass, entry, start, end))


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "gustl/recipe",
        probatio.Required("recipe_id"): cv.string,
        probatio.Optional("servings"): probatio.All(
            probatio.Coerce(float), probatio.Range(min=0.25, max=100)
        ),
    }
)
@callback
def ws_recipe(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Return a recipe, optionally scaled."""
    if (entry := _entry(hass)) is None:
        connection.send_error(msg["id"], "not_loaded", "Gustl is not loaded")
        return
    data: GustlData = entry.runtime_data
    try:
        recipe = data.recipes.get(msg["recipe_id"])
    except NotFoundError:
        connection.send_error(
            msg["id"], websocket_api.ERR_NOT_FOUND, "Recipe not found"
        )
        return
    connection.send_result(
        msg["id"], recipe_response(recipe, data, msg.get("servings"))
    )


@websocket_api.websocket_command({probatio.Required("type"): "gustl/subscribe"})
@callback
def ws_subscribe(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Send an event whenever recipes, plan, lists or cooking mode change."""
    if (entry := _entry(hass)) is None:
        connection.send_error(msg["id"], "not_loaded", "Gustl is not loaded")
        return
    data = entry.runtime_data
    removers: list[CALLBACK_TYPE] = []

    def listener(what: str) -> CALLBACK_TYPE:
        @callback
        def changed() -> None:
            connection.send_message(
                websocket_api.event_message(msg["id"], {"changed": what})
            )

        return changed

    for what, source in (
        ("recipes", data.recipes),
        ("plan", data.plan),
        ("shopping", data.shopping),
        ("pantry", data.pantry),
        ("cooking", data.cooking),
    ):
        removers.append(source.async_add_listener(listener(what)))

    @callback
    def unsubscribe() -> None:
        for remove in removers:
            remove()

    connection.subscriptions[msg["id"]] = unsubscribe
    connection.send_result(msg["id"])
