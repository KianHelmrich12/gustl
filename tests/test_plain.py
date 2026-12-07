"""Tests for reading pasted recipe texts without AI."""

from custom_components.gustl.recipes.plain import recipe_from_plain_text

TEXT = """Pfannkuchen
Für 4 Personen
Dünn und schnell.

Zutaten:
- 250 g Mehl
- 500 ml Milch
Für die Füllung:
• 2 EL Zucker

Zubereitung:
1. Alles verrühren und 10 Minuten quellen lassen.
2) In der Pfanne backen.
"""


def test_recipe_from_plain_text() -> None:
    recipe = recipe_from_plain_text(TEXT, servings=2)
    assert recipe is not None
    assert recipe.name == "Pfannkuchen"
    assert recipe.servings == 4
    assert recipe.description == "Dünn und schnell."
    assert [i.raw for i in recipe.ingredients] == [
        "250 g Mehl",
        "500 ml Milch",
        "2 EL Zucker",
    ]
    assert recipe.ingredients[0].quantity == 250
    assert recipe.ingredients[2].group == "Für die Füllung"
    assert [s.text for s in recipe.steps] == [
        "Alles verrühren und 10 Minuten quellen lassen.",
        "In der Pfanne backen.",
    ]
    assert recipe.steps[0].duration_s == 600
    assert recipe.source.origin == "text"


def test_recipe_from_plain_text_english_and_servings_heading() -> None:
    recipe = recipe_from_plain_text(
        "Dal\nIngredients for 3 servings\n250 g red lentils\nInstructions\nCook.",
        servings=2,
    )
    assert recipe is not None
    assert recipe.servings == 3
    assert [s.text for s in recipe.steps] == ["Cook."]


def test_recipe_from_plain_text_needs_sections() -> None:
    assert recipe_from_plain_text("", servings=2) is None
    assert recipe_from_plain_text("Dal mit Linsen", servings=2) is None
    # A preparation-time line is no steps heading.
    assert (
        recipe_from_plain_text(
            "Dal\nZutaten:\n250 g Linsen\nZubereitungszeit: 20 Minuten", servings=2
        )
        is None
    )
    assert (
        recipe_from_plain_text("Zutaten:\n1 Ei\nZubereitung:\nKochen.", servings=2)
        is None
    )
