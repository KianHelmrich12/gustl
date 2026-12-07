"""Tests for building the shopping list."""

from datetime import date

from custom_components.gustl.models import (
    MealPlanEntry,
    MealStatus,
    Recipe,
    ShoppingItem,
)
from custom_components.gustl.recipes.ingredients import parse_ingredient
from custom_components.gustl.shopping import (
    build_shopping_items,
    manual_item,
    merge_generated,
)

DAY = date(2026, 12, 8)


def _recipe(name: str, *lines: str, servings: float = 2) -> Recipe:
    return Recipe(
        name=name,
        servings=servings,
        ingredients=[parse_ingredient(line) for line in lines],
    )


def _meal(recipe: Recipe | None, **kwargs) -> MealPlanEntry:
    return MealPlanEntry(
        day=DAY,
        slot="dinner",
        title="x",
        recipe_id=recipe.id if recipe else None,
        **kwargs,
    )


def test_mixed_units_and_plain_items() -> None:
    a = _recipe("A", "800 g Mehl", "Eier", "2 Stück Zitronen")
    b = _recipe("B", "0,5 kg Mehl", "3 Eier", "1 Zitrone", "Basilikum")
    recipes = {r.id: r for r in (a, b)}
    items = build_shopping_items(
        [_meal(a), _meal(b), _meal(None), _meal(a, status=MealStatus.COOKED)],
        recipes | {"gone": a},
        default_servings=2,
        language="en",
    )
    summaries = {i.summary for i in items}
    assert "1.3 kg Mehl" in summaries  # g and kg summed
    assert "3 Eier" in summaries  # "Eier" without a quantity is merged in
    assert "Eier" not in summaries
    assert "2 pieces Zitronen" in summaries
    assert "1 Zitrone" in summaries
    assert "Basilikum" in summaries
    flour = next(i for i in items if i.food_key == "mehl")
    assert flour.description == "For: A, B"
    assert (flour.quantity, flour.unit) == (1.3, "kg")


def test_same_unit_over_1000_switches_to_kg() -> None:
    a = _recipe("A", "700 g Zucker")
    b = _recipe("B", "600 g Zucker")
    items = build_shopping_items(
        [_meal(a), _meal(b)], {a.id: a, b.id: b}, default_servings=2, language="de"
    )
    assert [i.summary for i in items] == ["1,3 kg Zucker"]


def test_unknown_recipe_and_missing_entries() -> None:
    a = _recipe("A", "1 Zwiebel")
    assert build_shopping_items([_meal(a)], {}, default_servings=2, language="de") == []


def test_manual_item_and_merge() -> None:
    item = manual_item(" 2 l Milch ")
    assert (item.summary, item.quantity, item.unit, item.aisle) == (
        "2 l Milch",
        2,
        "l",
        "dairy",
    )
    assert manual_item("").aisle == "other"
    kept = ShoppingItem(summary="Spülmittel")
    old = ShoppingItem(summary="alt", generated=True)
    new = ShoppingItem(summary="neu", generated=True)
    assert merge_generated([old, kept], [new]) == [kept, new]
