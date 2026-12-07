"""Tests for text helpers."""

import pytest

from custom_components.gustl.recipes.text import (
    clean_text,
    extract_duration_seconds,
    extract_temperature_c,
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
