"""Tests for the schema.org/Recipe JSON-LD parser with fixtures of typical page structures."""

import json
from pathlib import Path

import pytest

from custom_components.gustl.models import ImportOrigin
from custom_components.gustl.recipes.jsonld import (
    NoRecipeFoundError,
    page_text,
    parse_recipe_html,
)

FIXTURES = Path(__file__).parent / "fixtures" / "jsonld"


def _load(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


def test_wordpress_graph_with_sections() -> None:
    recipe = parse_recipe_html(
        _load("wordpress_wprm_graph.html"),
        url="https://blog.example/zucchini-feta-pasta/",
    )
    assert recipe.name == "Zucchini-Feta-Pasta"
    assert (
        recipe.description
        == "Schnelle Sommerpasta mit Zucchini, Feta und Zitrone – in 25 Minuten fertig."
    )
    assert recipe.servings == 4
    assert recipe.yield_text == "4 Portionen"
    assert (recipe.prep_minutes, recipe.cook_minutes, recipe.total_minutes) == (
        10,
        15,
        25,
    )
    assert (
        recipe.image_url
        == "https://blog.example/wp-content/uploads/zucchini-feta-pasta.jpg"
    )
    assert [i.food for i in recipe.ingredients][:3] == ["Spaghetti", "Zucchini", "Feta"]
    assert recipe.ingredients[0].quantity == 400
    assert recipe.ingredients[5].note == "Abrieb und Saft"
    assert [s.group for s in recipe.steps] == [
        "Vorbereitung",
        "Kochen",
        "Kochen",
        "Kochen",
    ]
    assert recipe.steps[1].duration_s == 540
    assert (
        recipe.steps[2].text
        == "Zucchini im Öl 5 Minuten anbraten, Knoblauch kurz mitbraten."
    )
    assert recipe.tags == [
        "Pasta",
        "vegetarisch",
        "schnell",
        "Hauptgericht",
        "Italienisch",
    ]
    assert recipe.cuisine == "Italienisch"
    assert recipe.course == "Hauptgericht"
    assert recipe.source.origin is ImportOrigin.URL
    assert recipe.source.url == "https://blog.example/zucchini-feta-pasta/"
    assert recipe.source.name == "Anna Beispiel"
    assert recipe.nutrition == {"calories": "610 kcal", "servingSize": "1 Portion"}


def test_portal_with_instruction_string() -> None:
    recipe = parse_recipe_html(_load("portal_single_string.html"))
    assert recipe.name == "Linsen-Dal mit Spinat"
    assert recipe.description.startswith("Linsen-Dal mit Spinat - wärmend & würzig.")
    assert recipe.servings == 4
    assert recipe.total_minutes == 35
    assert len(recipe.steps) == 4
    assert recipe.steps[2].duration_s == 1200
    assert recipe.ingredients[0].food == "Linsen"
    assert recipe.ingredients[0].note == "rote"
    assert recipe.ingredients[3].unit == "can"
    assert recipe.ingredients[3].note == "400 ml"
    assert "vegan" in recipe.tags
    assert recipe.source.name == "Rezeptportal"
    assert recipe.image_url == "https://img.portal.example/dal.jpg"


def test_toplevel_list_with_cdata_and_groups() -> None:
    recipe = parse_recipe_html(_load("toplevel_list_cdata.html"))
    assert recipe.name == "Apfelkuchen vom Blech"
    assert recipe.servings == 20
    assert recipe.image_url == "https://backstube.example/apfelkuchen.webp"
    assert [i.group for i in recipe.ingredients] == ["Für den Teig"] * 5 + [
        "Für den Belag"
    ] * 2
    assert recipe.ingredients[5].quantity == 1.5
    assert recipe.ingredients[5].unit == "kg"
    assert recipe.steps[0].temperature_c == 180
    assert recipe.steps[2].duration_s == 45 * 60
    assert recipe.duration_minutes == 75


def test_english_imperial_units() -> None:
    recipe = parse_recipe_html(_load("english_imperial.html"))
    assert recipe.name == "Weeknight Chili"
    assert recipe.description == "A hearty chili that is ready in an hour."
    assert recipe.servings == 6
    beef = recipe.ingredients[0]
    assert (round(beef.quantity), beef.unit, beef.food) == (454, "g", "ground beef")
    assert recipe.ingredients[2].unit == "ml"
    assert recipe.ingredients[3].note == "15 oz; drained"
    assert recipe.source.name == "Example Kitchen"
    assert recipe.image_url == "https://kitchen.example/chili-16x9.jpg"


def test_no_recipe() -> None:
    with pytest.raises(NoRecipeFoundError):
        parse_recipe_html(_load("no_recipe.html"))
    with pytest.raises(NoRecipeFoundError):
        parse_recipe_html("<html></html>")


def _page(node: dict) -> str:
    return f'<script type="application/ld+json">{json.dumps(node)}</script>'


def test_edge_cases() -> None:
    recipe = parse_recipe_html(
        _page(
            {
                "@type": "Recipe",
                "name": "Brot",
                "recipeYield": ["ein Laib"],
                "recipeIngredient": "500 g Mehl\n\n10 g Salz\n<b></b>",
                "recipeInstructions": [{"@type": "HowToStep"}, "Kneten.", 42],
                "image": [{"@type": "ImageObject"}, "relative.jpg"],
                "nutrition": "viel",
                "author": [{"name": "Bäckerin"}],
            }
        )
    )
    assert recipe.servings == 4  # default when the yield has no number
    assert recipe.yield_text == "ein Laib"
    assert [i.food for i in recipe.ingredients] == ["Mehl", "Salz"]
    assert [s.text for s in recipe.steps] == ["Kneten."]
    assert recipe.image_url is None
    assert recipe.nutrition is None
    assert recipe.source.name == "Bäckerin"

    recipe = parse_recipe_html(
        _page(
            {
                "@type": "Recipe",
                "name": "X",
                "recipeYield": "ein Blech",
                "recipeIngredient": 5,
            }
        )
    )
    assert recipe.yield_text == "ein Blech"
    assert recipe.ingredients == []
    assert recipe.steps == []

    recipe = parse_recipe_html(
        _page({"@type": "Recipe", "name": "Y", "recipeYield": [], "keywords": 7})
    )
    assert recipe.yield_text is None
    assert recipe.tags == []

    with pytest.raises(NoRecipeFoundError):
        parse_recipe_html(_page({"@type": "Recipe", "description": "ohne Namen"}))


def test_times_beyond_plain_iso() -> None:
    """Long ISO forms and free-text times, as some sites publish them."""
    recipe = parse_recipe_html(
        _page(
            {
                "@type": "Recipe",
                "name": "Schmorbraten",
                "prepTime": "P0Y0M0DT0H20M0.000S",
                "cookTime": "2 Stunden 30 Minuten",
                "totalTime": "PT2H50M",
            }
        )
    )
    assert (recipe.prep_minutes, recipe.cook_minutes, recipe.total_minutes) == (
        20,
        150,
        170,
    )


def test_page_text() -> None:
    html = (
        "<html><head><title>Kuchen</title><style>p{}</style></head><body>"
        "<nav>Menü</nav><h1>Apfelkuchen</h1><ul><li>200 g Mehl</li><li>2 Eier</li>"
        "</ul><p>Alles   verr&uuml;hren.</p><script>var x</script>"
        "<footer>Impressum</footer></body></html>"
    )
    assert (
        page_text(html) == "Kuchen\nApfelkuchen\n200 g Mehl\n2 Eier\nAlles verrühren."
    )
    assert page_text(html, max_chars=6) == "Kuchen"
