"""Text helpers: HTML cleanup, ISO 8601 durations, times and temperatures in steps."""

from __future__ import annotations

import html
import re

_TAG_RE = re.compile(r"<[^>]+>")
_SPACES_RE = re.compile(r"\s+")
_SPACE_BEFORE_PUNCT_RE = re.compile(r"\s+([.,;:!?)])")
_ISO_DURATION_RE = re.compile(
    r"^P(?:(?P<days>\d+(?:\.\d+)?)D)?"
    r"(?:T(?:(?P<hours>\d+(?:\.\d+)?)H)?(?:(?P<minutes>\d+(?:\.\d+)?)M)?"
    r"(?:(?P<seconds>\d+(?:\.\d+)?)S)?)?$",
    re.IGNORECASE,
)

_NUM = r"(\d+(?:[.,]\d+)?)"
_RANGE = rf"{_NUM}(?:\s*(?:-|–|bis|to)\s*{_NUM})?"
_DURATION_RE = re.compile(
    rf"{_RANGE}\s*(?P<unit>"
    r"stunden|stunde|std|hours|hour|hrs|hr|h|"
    r"minuten|minute|min|mins|minutes|"
    r"sekunden|sekunde|sek|seconds|second|secs|sec|s"
    r")\b\.?",
    re.IGNORECASE,
)
_TEMPERATURE_RE = re.compile(
    rf"{_NUM}\s*(?:°\s*(?P<scale>[CF])?|grad(?:\s+celsius)?\b|degrees?\s*(?P<scale2>[CF])?\b)",
    re.IGNORECASE,
)


def clean_text(value: object) -> str:
    """Return plain text: HTML tags removed, entities decoded, spaces collapsed."""
    if value is None:
        return ""
    text = html.unescape(str(value))
    text = _TAG_RE.sub(" ", text)
    text = _SPACES_RE.sub(" ", text).strip()
    return _SPACE_BEFORE_PUNCT_RE.sub(r"\1", text)


def parse_iso_duration(value: object) -> int | None:
    """Return minutes for an ISO 8601 duration such as ``PT1H30M``."""
    if not isinstance(value, str) or not (
        match := _ISO_DURATION_RE.match(value.strip())
    ):
        return None
    parts = {k: float(v) for k, v in match.groupdict().items() if v}
    if not parts:
        return None
    minutes = (
        parts.get("days", 0) * 1440
        + parts.get("hours", 0) * 60
        + parts.get("minutes", 0)
        + parts.get("seconds", 0) / 60
    )
    return round(minutes) or None


def _num(value: str) -> float:
    return float(value.replace(",", "."))


def extract_duration_seconds(text: str) -> int | None:
    """Return the longest duration mentioned in a step, in seconds.

    For a range (``10–12 Minuten``) the upper bound is used, so a timer does not
    ring too early.
    """
    best: int | None = None
    for match in _DURATION_RE.finditer(text):
        value = _num(match.group(2) or match.group(1))
        unit = match["unit"].lower()
        if unit.startswith(("st", "h")):
            seconds = value * 3600
        elif unit.startswith("m"):
            seconds = value * 60
        else:
            seconds = value
        if best is None or seconds > best:
            best = int(seconds)
    return best


def extract_temperature_c(text: str) -> int | None:
    """Return an oven temperature in °C mentioned in a step."""
    for match in _TEMPERATURE_RE.finditer(text):
        value = _num(match.group(1))
        scale = (match["scale"] or match["scale2"] or "C").upper()
        if scale == "F":
            value = (value - 32) * 5 / 9
        # Plausible cooking temperatures only; skips "2 Grad" in fridge notes etc.
        if 30 <= value <= 300:
            return int(round(value / 5) * 5)
    return None
