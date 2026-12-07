"""Tests for units, scaling and aisles."""

import pytest

from custom_components.gustl.models import Recipe
from custom_components.gustl.recipes.aisles import Aisle, classify_aisle
from custom_components.gustl.recipes.ingredients import food_key, parse_ingredient
from custom_components.gustl.recipes.scaling import scale_ingredients
from custom_components.gustl.recipes.units import (
    Dimension,
    best_unit,
    dimension,
    lookup_unit,
    to_base,
    to_metric,
    unit_label,
)


def test_lookup_unit() -> None:
    assert lookup_unit("EL") == "tbsp"
    assert lookup_unit("Pck.") == "pack"
    assert lookup_unit("fl oz") == "fl_oz"
    assert lookup_unit("Handtuch") is None


def test_conversions() -> None:
    assert to_metric(2, "oz") == (pytest.approx(56.699), "g")
    assert to_metric(None, "cup") == (None, "ml")
    assert to_metric(2, "g") == (2, "g")
    assert to_base(1.5, "kg") == (1500, Dimension.MASS)
    assert to_base(2, "tbsp") == (30, Dimension.VOLUME)
    assert to_base(3, "piece") == (3, None)
    assert to_base(3, None) == (3, None)
    assert dimension("l") is Dimension.VOLUME
    assert dimension(None) is None
    assert best_unit(1500, Dimension.MASS) == (1.5, "kg")
    assert best_unit(250, Dimension.VOLUME) == (250, "ml")
    assert best_unit(2000, Dimension.VOLUME) == (2, "l")


def test_unit_label() -> None:
    assert unit_label("clove", 1, "de") == "Zehe"
    assert unit_label("clove", 2, "de") == "Zehen"
    assert unit_label("clove", 2, "en") == "cloves"
    assert unit_label(None, 2, "de") == ""
    assert unit_label("weird", 2, "de") == "weird"


def test_scale_ingredients() -> None:
    recipe = Recipe(
        name="Test",
        servings=4,
        ingredients=[
            parse_ingredient("400 g Nudeln"),
            parse_ingredient("2-3 Zehen Knoblauch"),
            parse_ingredient("Salz"),
        ],
    )
    scaled = scale_ingredients(recipe, 2)
    assert scaled[0].quantity == 200
    assert (scaled[1].quantity, scaled[1].quantity_max) == (1, 1.5)
    assert scaled[2].quantity is None
    assert recipe.ingredients[0].quantity == 400  # original untouched
    with pytest.raises(ValueError, match="positive"):
        scale_ingredients(recipe, 0)


@pytest.mark.parametrize(
    ("food", "aisle"),
    [
        ("Zwiebeln", Aisle.PRODUCE),
        ("Rote Zwiebel", Aisle.PRODUCE),
        ("Kirschtomaten", Aisle.PRODUCE),
        ("Feta", Aisle.DAIRY),
        ("Olivenöl", Aisle.DRY_GOODS),
        ("Spaghetti", Aisle.DRY_GOODS),
        ("Hähnchenbrust", Aisle.MEAT_FISH),
        ("Salz", Aisle.SPICES),
        ("Kokosmilch", Aisle.CANNED),
        ("Spülmittel", Aisle.OTHER),
        ("ground beef", Aisle.MEAT_FISH),
    ],
)
def test_classify_aisle(food, aisle) -> None:
    assert classify_aisle(food_key(food)) is aisle
