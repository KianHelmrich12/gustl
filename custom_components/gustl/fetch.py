"""Download recipe pages."""

from __future__ import annotations

import aiohttp
from yarl import URL

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import FETCH_TIMEOUT, LOGGER, MAX_PAGE_BYTES, USER_AGENT


class FetchError(Exception):
    """The page could not be downloaded."""


def validate_url(url: str) -> str:
    """Return the URL if it is an absolute http(s) URL."""
    parsed = URL(url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.host:
        raise FetchError(f"Not an http(s) URL: {url}")
    return str(parsed)


async def async_fetch_page(hass: HomeAssistant, url: str) -> str:
    """Download a page and return its text."""
    url = validate_url(url)
    session = async_get_clientsession(hass)
    try:
        async with session.get(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "text/html,application/xhtml+xml",
                "Accept-Language": "de,en;q=0.8",
            },
            timeout=aiohttp.ClientTimeout(total=FETCH_TIMEOUT),
            allow_redirects=True,
        ) as response:
            if response.status >= 400:
                raise FetchError(f"HTTP {response.status}")
            body = await response.content.read(MAX_PAGE_BYTES + 1)
            if len(body) > MAX_PAGE_BYTES:
                raise FetchError("Page too large")
            encoding = response.charset or "utf-8"
    except (aiohttp.ClientError, TimeoutError) as err:
        LOGGER.debug("Fetching %s failed: %s", url, err)
        raise FetchError(str(err) or type(err).__name__) from err
    try:
        return body.decode(encoding, errors="replace")
    except LookupError:  # unknown charset name
        return body.decode("utf-8", errors="replace")
