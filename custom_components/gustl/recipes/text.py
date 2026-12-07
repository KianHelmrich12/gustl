"""Text helpers: HTML cleanup, ISO 8601 durations, times and temperatures in steps."""

from __future__ import annotations

import html
import re

_TAG_RE = re.compile(r"<[^>]+>")
_SPACES_RE = re.compile(r"\s+")
_SPACE_BEFORE_PUNCT_RE = re.compile(r"\s+([.,;:!?)])")
_ISO_DURATION_RE = re.compile(
    r"^P(?:(?P<years>\d+(?:\.\d+)?)Y)?(?:(?P<months>\d+(?:\.\d+)?)M)?"
    r"(?:(?P<weeks>\d+(?:\.\d+)?)W)?(?:(?P<days>\d+(?:\.\d+)?)D)?"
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
# Words that may join the parts of a compound duration: "1 Stunde und 30 Minuten".
_JOINER_RE = re.compile(r"^\s*(?:,|und|and|&)?\s*$", re.IGNORECASE)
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
    if not parts or parts.get("years") or parts.get("months"):
        # Years and months have no fixed length and are no cooking times.
        return None
    minutes = (
        parts.get("weeks", 0) * 10080
        + parts.get("days", 0) * 1440
        + parts.get("hours", 0) * 60
        + parts.get("minutes", 0)
        + parts.get("seconds", 0) / 60
    )
    return round(minutes) or None


def _num(value: str) -> float:
    return float(value.replace(",", "."))


def _unit_seconds(unit: str) -> int:
    unit = unit.lower()
    if unit.startswith(("st", "h")):
        return 3600
    if unit.startswith("m"):
        return 60
    return 1


def _durations_seconds(text: str) -> list[int]:
    """Return every duration mentioned in ``text``, in seconds.

    Parts written as one duration (``1 Stunde 30 Minuten``, ``1 h und 15 min``)
    are added up. For a range (``10–12 Minuten``) the upper bound is used, so a
    timer does not ring too early.
    """
    found: list[int] = []
    last_end: int | None = None
    last_unit = 0
    for match in _DURATION_RE.finditer(text):
        unit = _unit_seconds(match["unit"])
        seconds = _num(match.group(2) or match.group(1)) * unit
        if (
            last_end is not None
            and unit < last_unit
            and _JOINER_RE.match(text[last_end : match.start()])
        ):
            found[-1] += round(seconds)
        else:
            found.append(round(seconds))
        last_end, last_unit = match.end(), unit
    return found


def extract_duration_seconds(text: str) -> int | None:
    """Return the longest duration mentioned in a step, in seconds."""
    return max(_durations_seconds(text), default=None)


def parse_duration_minutes(value: object) -> int | None:
    """Return minutes for a recipe time.

    Accepts ISO 8601 (``PT1H30M``), a number of minutes and free text such as
    ``1 Stunde 30 Minuten`` or ``45 min``, as some sites and exports use.
    """
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int | float):
        return round(value) if value > 0 else None
    if not isinstance(value, str):
        return None
    if (minutes := parse_iso_duration(value)) is not None:
        return minutes
    text = value.strip()
    if text.isdigit():
        return int(text) or None
    if not (seconds := extract_duration_seconds(text)):
        return None
    return round(seconds / 60) or None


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
