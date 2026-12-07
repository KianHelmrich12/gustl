"""Tests for text helpers."""

import pytest

from custom_components.gustl.recipes.text import (
    clean_text,
    extract_duration_seconds,
    extract_temperature_c,
    parse_duration_minutes,
    parse_iso_duration,
)


@pytest.mark.parametrize(
    ("value", "minutes"),
    [
        ("PT30M", 30),
        ("PT1H30M", 90),
        ("PT2H", 120),
        ("P0DT0H45M", 45),
        ("PT90S", 2),
        ("PT0M", None),
        ("", None),
        (None, None),
        ("30 min", None),
        ("P1D", 1440),
        ("pt1h30m", 90),
        ("P0Y0M0DT1H30M0.000S", 90),
        ("P1W", 10080),
        ("P1M", None),
    ],
)
def test_parse_iso_duration(value, minutes) -> None:
    assert parse_iso_duration(value) == minutes


@pytest.mark.parametrize(
    ("text", "seconds"),
    [
        ("Nudeln 9 Minuten kochen.", 540),
        ("10–12 Min. backen", 720),
        ("1 Stunde ruhen lassen, dann 5 Minuten kneten", 3600),
        ("Simmer for 15 minutes.", 900),
        ("Bake 1.5 hours", 5400),
        ("Alles verrühren.", None),
        ("1 Stunde 30 Minuten backen.", 5400),
        ("1 Std. und 15 Min. schmoren", 4500),
        ("Bake for 1 hour, 10 minutes.", 4200),
        ("2 Minuten rühren, dann 1 Stunde ruhen lassen", 3600),
        ("5 Minuten anbraten, 30 Sekunden ablöschen", 300),
    ],
)
def test_extract_duration(text, seconds) -> None:
    assert extract_duration_seconds(text) == seconds


@pytest.mark.parametrize(
    ("text", "temp"),
    [
        ("Ofen auf 180 °C vorheizen.", 180),
        ("Bei 200°C Umluft backen", 200),
        ("bei 175 Grad backen", 175),
        ("Preheat oven to 350°F.", 175),
        ("Preheat to 220 degrees C", 220),
        ("Im Kühlschrank bei 4 °C lagern", None),
        ("Keine Temperatur", None),
    ],
)
def test_extract_temperature(text, temp) -> None:
    assert extract_temperature_c(text) == temp


def test_clean_text() -> None:
    assert (
        clean_text("<p>Tomaten &amp; <b>Feta</b></p>\n  würfeln")
        == "Tomaten & Feta würfeln"
    )
    assert clean_text(None) == ""


def test_edge_cases() -> None:
    assert parse_iso_duration("PT") is None
    assert parse_iso_duration("P") is None
    assert extract_duration_seconds("30 Sekunden pürieren") == 30


@pytest.mark.parametrize(
    ("value", "minutes"),
    [
        ("PT1H30M", 90),
        ("1 Stunde 30 Minuten", 90),
        ("45 min", 45),
        ("1 hour", 60),
        ("30", 30),
        (25, 25),
        (0, None),
        ("0", None),
        ("", None),
        (None, None),
        (True, None),
        ("ein paar Minuten", None),
    ],
)
def test_parse_duration_minutes(value, minutes) -> None:
    assert parse_duration_minutes(value) == minutes
