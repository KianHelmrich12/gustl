"""Tests for the diet and exclusion checks."""

import pytest

from custom_components.gustl.const import Diet
from custom_components.gustl.models import Recipe
from custom_components.gustl.recipes.diet import (
    fits_diet,
    ingredient_allowed,
    matches_any,
)
from custom_components.gustl.recipes.ingredients import food_key, parse_ingredient


def _recipe(*lines: str, tags: list[str] | None = None) -> Recipe:
    return Recipe(
        name="R",
        ingredients=[parse_ingredient(line) for line in lines],
        tags=tags or [],
    )


@pytest.mark.parametrize(
    ("food", "diet", "allowed"),
    [
        ("Hähnchenbrust", Diet.VEGETARIAN, False),
        ("Hähnchen", Diet.VEGETARIAN, False),
        ("Clementinen", Diet.VEGAN, True),
        ("Rinderhackfleisch", Diet.PESCETARIAN, False),
        ("Lachsfilet", Diet.PESCETARIAN, True),
        ("Lachsfilet", Diet.VEGETARIAN, False),
        ("Butter", Diet.VEGETARIAN, True),
        ("Butter", Diet.VEGAN, False),
        ("Hafermilch", Diet.VEGAN, True),
        ("Erdnussbutter", Diet.VEGAN, True),
        ("Eier", Diet.VEGAN, False),
        ("Speck", Diet.FLEXITARIAN, True),
        ("Zwiebel", Diet.VEGAN, True),
        ("chicken thighs", Diet.VEGETARIAN, False),
        ("fish sauce", Diet.VEGETARIAN, False),
    ],
)
def test_ingredient_allowed(food: str, diet: Diet, allowed: bool) -> None:
    assert ingredient_allowed(food_key(food), diet) is allowed


def test_fits_diet_checks_ingredients_and_trusts_tags() -> None:
    curry = _recipe("400 g Kichererbsen", "200 ml Kokosmilch", "1 Zwiebel")
    carbonara = _recipe("200 g Spaghetti", "100 g Speck", "2 Eier")
    assert fits_diet(curry, Diet.VEGAN)
    assert not fits_diet(carbonara, Diet.VEGETARIAN)
    assert fits_diet(carbonara, Diet.OMNIVORE)
    tagged = _recipe("100 g Butter", tags=["Vegan"])
    assert fits_diet(tagged, Diet.VEGAN)
    assert fits_diet(tagged, Diet.VEGETARIAN)


def test_matches_any() -> None:
    recipe = _recipe("2 EL Erdnussbutter", "1 Paprika", "Koriander, gehackt")
    assert matches_any(recipe, ["Erdnuss", "Pilze", " ", "koriander"]) == [
        "Erdnuss",
        "koriander",
    ]
