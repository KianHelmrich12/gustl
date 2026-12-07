"""Gustl: recipes, meal planning, shopping lists and cooking for Home Assistant."""

from __future__ import annotations

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import (
    config_validation as cv,
    entity_registry as er,
    issue_registry as ir,
)
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.typing import ConfigType
from homeassistant.util.hass_dict import HassKey

from .const import DOMAIN
from .cooking import CookingManager
from .data import GustlConfigEntry, GustlData
from .frontend import async_register_panel, async_remove_panel, async_setup_frontend
from .services import async_setup_services
from .settings import GustlSettings
from .storage import (
    PantryRepository,
    PlanRepository,
    RecipeRepository,
    ShoppingRepository,
)
from .websocket_api import async_setup_websocket_api

PLATFORMS: list[Platform] = [
    Platform.CALENDAR,
    Platform.SENSOR,
    Platform.TIMER_LIST,
    Platform.TODO,
]
DATA_MODULE_URL: HassKey[str | None] = HassKey(f"{DOMAIN}_module_url")

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the Gustl actions, websocket commands and frontend module."""
    async_setup_services(hass)
    async_setup_websocket_api(hass)
    hass.data[DATA_MODULE_URL] = await async_setup_frontend(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: GustlConfigEntry) -> bool:
    """Set up Gustl from a config entry."""
    recipes = RecipeRepository(hass)
    plan = PlanRepository(hass)
    shopping = ShoppingRepository(hass)
    pantry = PantryRepository(hass)
    for repository in (recipes, plan, shopping, pantry):
        await repository.async_load()

    settings = GustlSettings.from_options(
        dict(entry.options), default_language=_default_language(hass)
    )
    entry.runtime_data = GustlData(
        settings=settings,
        recipes=recipes,
        plan=plan,
        shopping=shopping,
        pantry=pantry,
        cooking=CookingManager(hass, settings, recipes, plan, pantry),
    )
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await async_register_panel(hass, hass.data.get(DATA_MODULE_URL))
    # AI integrations may load after Gustl, so check once HA has started.

    @callback
    def _check(hass: HomeAssistant) -> None:
        async_check_ai_entity(hass, entry)

    entry.async_on_unload(async_at_started(hass, _check))
    return True


@callback
def async_check_ai_entity(hass: HomeAssistant, entry: GustlConfigEntry) -> None:
    """Raise a repair issue if the chosen AI Task entity is gone."""
    entity_id = entry.runtime_data.settings.ai_task_entity
    issue_id = f"ai_task_entity_missing_{entry.entry_id}"
    if (
        entity_id
        and hass.states.get(entity_id) is None
        and er.async_get(hass).async_get(entity_id) is None
    ):
        ir.async_create_issue(
            hass,
            DOMAIN,
            issue_id,
            config_entry_id=entry.entry_id,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key="ai_task_entity_missing",
            translation_placeholders={"entity_id": entity_id},
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, issue_id)


async def async_unload_entry(hass: HomeAssistant, entry: GustlConfigEntry) -> bool:
    """Unload a config entry."""
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    async_remove_panel(hass)
    data = entry.runtime_data
    for repository in (data.recipes, data.plan, data.shopping, data.pantry):
        await repository.async_flush()
    return True


def _default_language(hass: HomeAssistant) -> str:
    return "de" if hass.config.language.startswith("de") else "en"
