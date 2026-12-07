"""Sidebar panel and dashboard cards (one JavaScript module)."""

from __future__ import annotations

import hashlib
from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

from .const import FRONTEND_URL, PANEL_URL

FRONTEND_DIR = Path(__file__).parent / "frontend"
MODULE = "gustl.js"


def _module_version() -> str:
    return hashlib.sha256((FRONTEND_DIR / MODULE).read_bytes()).hexdigest()[:12]


async def async_setup_frontend(hass: HomeAssistant) -> str | None:
    """Serve the module and load the cards on every dashboard; return its URL.

    Returns ``None`` without a frontend (e.g. in tests or headless setups).
    """
    if "frontend" not in hass.config.components:
        return None
    await hass.http.async_register_static_paths(
        [StaticPathConfig(FRONTEND_URL, str(FRONTEND_DIR), cache_headers=True)]
    )
    version = await hass.async_add_executor_job(_module_version)
    url = f"{FRONTEND_URL}/{MODULE}?v={version}"
    frontend.add_extra_js_url(hass, url)
    return url


async def async_register_panel(hass: HomeAssistant, url: str | None) -> None:
    """Add Gustl to the sidebar."""
    if url is None:
        return
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_URL,
        webcomponent_name="gustl-panel",
        sidebar_title="Gustl",
        sidebar_icon="mdi:chef-hat",
        module_url=url,
        require_admin=False,
    )


def async_remove_panel(hass: HomeAssistant) -> None:
    """Remove Gustl from the sidebar."""
    if "frontend" not in hass.config.components:
        return
    frontend.async_remove_panel(hass, PANEL_URL, warn_if_unknown=False)
