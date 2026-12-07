"""Fixtures for Gustl tests."""

from datetime import date
from pathlib import Path

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.gustl.const import DOMAIN, ConfKey
from homeassistant.core import HomeAssistant

FIXTURES = Path(__file__).parent / "fixtures"

OPTIONS = {
    ConfKey.HOUSEHOLD_SIZE: 2,
    ConfKey.LANGUAGE: "de",
    ConfKey.DIET: "vegetarian",
    ConfKey.SLOTS: ["lunch", "dinner"],
    ConfKey.EXCLUSIONS: ["Erdnüsse"],
}


@pytest.fixture
async def hass_tz(hass: HomeAssistant) -> HomeAssistant:
    """Run tests in a fixed time zone."""
    await hass.config.async_set_time_zone("Europe/Berlin")
    hass.config.language = "de"
    return hass


@pytest.fixture
def config_entry() -> MockConfigEntry:
    """Return a Gustl config entry."""
    return MockConfigEntry(domain=DOMAIN, title="Gustl", data={}, options=dict(OPTIONS))


@pytest.fixture
async def init_integration(
    hass_tz: HomeAssistant, config_entry: MockConfigEntry
) -> MockConfigEntry:
    """Set up Gustl."""
    config_entry.add_to_hass(hass_tz)
    assert await hass_tz.config_entries.async_setup(config_entry.entry_id)
    await hass_tz.async_block_till_done()
    return config_entry


@pytest.fixture
def jsonld_page() -> str:
    """Return a recipe page with JSON-LD."""
    return (FIXTURES / "jsonld" / "wordpress_wprm_graph.html").read_text(
        encoding="utf-8"
    )


@pytest.fixture
def today() -> date:
    """Return a fixed 'today' (a Monday)."""
    return date(2026, 12, 7)
