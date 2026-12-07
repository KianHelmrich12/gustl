"""Gustl: recipes, meal planning, shopping lists and cooking for Home Assistant."""

from __future__ import annotations

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN
from .data import GustlConfigEntry, GustlData
from .services import async_setup_services
from .settings import GustlSettings
from .storage import PlanRepository, RecipeRepository, ShoppingRepository

PLATFORMS: list[Platform] = [Platform.CALENDAR, Platform.TODO]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the Gustl actions."""
    async_setup_services(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: GustlConfigEntry) -> bool:
    """Set up Gustl from a config entry."""
    recipes = RecipeRepository(hass)
    plan = PlanRepository(hass)
    shopping = ShoppingRepository(hass)
    await recipes.async_load()
    await plan.async_load()
    await shopping.async_load()

    entry.runtime_data = GustlData(
        settings=GustlSettings.from_options(
            dict(entry.options), default_language=_default_language(hass)
        ),
        recipes=recipes,
        plan=plan,
        shopping=shopping,
    )
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: GustlConfigEntry) -> bool:
    """Unload a config entry."""
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    data = entry.runtime_data
    for repository in (data.recipes, data.plan, data.shopping):
        await repository.async_flush()
    return True


def _default_language(hass: HomeAssistant) -> str:
    return "de" if hass.config.language.startswith("de") else "en"
