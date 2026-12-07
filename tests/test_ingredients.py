"""Tests for ingredient parsing and formatting."""

import pytest

from custom_components.gustl.recipes.ingredients import (
    food_key,
    format_ingredient,
    format_quantity,
    parse_ingredient,
    parse_number,
)


@pytest.mark.parametrize(
    ("raw", "quantity", "quantity_max", "unit", "food", "note"),
    [
        ("200 g Mehl", 200, None, "g", "Mehl", None),
        ("200g Mehl (Type 405), gesiebt", 200, None, "g", "Mehl", "Type 405; gesiebt"),
        ("1 ½ EL Olivenöl", 1.5, None, "tbsp", "Olivenöl", None),
        ("1½ TL Salz", 1.5, None, "tsp", "Salz", None),
        ("½ Bund Petersilie", 0.5, None, "bunch", "Petersilie", None),
        ("2-3 Zehen Knoblauch", 2, 3, "clove", "Knoblauch", None),
        ("2 – 3 Zwiebeln", 2, 3, None, "Zwiebeln", None),
        ("0,5 l Milch", 0.5, None, "l", "Milch", None),
        ("1 Prise Salz", 1, None, "pinch", "Salz", None),
        ("3 Eier", 3, None, None, "Eier", None),
        ("Salz und Pfeffer", None, None, None, "Salz und Pfeffer", None),
        ("1 Dose Tomaten (400 g)", 1, None, "can", "Tomaten", "400 g"),
        ("2 cups flour", 480, None, "ml", "flour", None),
        ("1 lb ground beef", 453.592, None, "g", "ground beef", None),
        ("1 1/2 Pck. Backpulver", 1.5, None, "pack", "Backpulver", None),
        ("1 Stange Lauch", 1, None, "stalk", "Lauch", None),
        ("2 große Gläser Wasser", 2, None, None, "große Gläser Wasser", None),
    ],
)
def test_parse_ingredient(raw, quantity, quantity_max, unit, food, note) -> None:
    line = parse_ingredient(raw)
    assert (
        line.quantity == pytest.approx(quantity) if quantity else line.quantity is None
    )
    assert (
        line.quantity_max == pytest.approx(quantity_max)
        if quantity_max
        else line.quantity_max is None
    )
    assert line.unit == unit
    assert line.food == food
    assert line.note == note
    assert line.raw == raw


def test_parse_ingredient_optional_and_group() -> None:
    line = parse_ingredient("Chiliflocken nach Belieben", group="Topping")
    assert line.optional is True
    assert line.group == "Topping"


def test_g_is_not_taken_from_a_word() -> None:
    line = parse_ingredient("2 Gurken")
    assert line.unit is None
    assert line.food == "Gurken"


@pytest.mark.parametrize(
    ("text", "value"),
    [("1", 1), ("0,5", 0.5), ("1/2", 0.5), ("1 1/2", 1.5), ("2.25", 2.25)],
)
def test_parse_number(text, value) -> None:
    assert parse_number(text) == value


def test_food_key_groups_singular_and_plural() -> None:
    assert food_key("Zwiebel") == food_key("Zwiebeln")
    assert food_key("Möhren") == food_key("Möhre")
    assert food_key("Tomatoes") == food_key("Tomato") or food_key(
        "Tomatoes"
    ).startswith("tomato")
    assert food_key("Rote Zwiebel") == "rote_zwiebel"
    assert food_key("") == ""


@pytest.mark.parametrize(
    ("quantity", "unit", "language", "expected"),
    [
        (0.5, "tbsp", "de", "½"),
        (1.5, "tsp", "de", "1½"),
        (2, "piece", "de", "2"),
        (0.3333, None, "de", "⅓"),
        (123, "g", "de", "125"),
        (12.4, "g", "de", "12"),
        (1.25, "l", "de", "1,2"),
        (1.25, "l", "en", "1.2"),
        (0.4, "tbsp", "de", "0,4"),
    ],
)
def test_format_quantity(quantity, unit, language, expected) -> None:
    assert format_quantity(quantity, unit, language) == expected


def test_format_ingredient() -> None:
    assert (
        format_ingredient(parse_ingredient("200 g Mehl, gesiebt"))
        == "200 g Mehl (gesiebt)"
    )
    assert (
        format_ingredient(parse_ingredient("2 Zehen Knoblauch")) == "2 Zehen Knoblauch"
    )
    assert (
        format_ingredient(parse_ingredient("2 Zehen Knoblauch"), "en")
        == "2 cloves Knoblauch"
    )
    assert (
        format_ingredient(parse_ingredient("2-3 EL Öl"), with_note=False) == "2–3 EL Öl"
    )
    assert format_ingredient(parse_ingredient("Salz")) == "Salz"
