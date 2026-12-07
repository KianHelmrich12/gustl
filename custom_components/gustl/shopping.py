"""Build the shopping list from the meal plan."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field

from .models import IngredientLine, MealPlanEntry, MealStatus, Recipe, ShoppingItem
from .recipes.aisles import DEFAULT_AISLE_ORDER, Aisle, classify_aisle
from .recipes.ingredients import format_quantity, parse_ingredient
from .recipes.scaling import scale_ingredients
from .recipes.units import (
    UNITS,
    Dimension,
    best_unit,
    dimension,
    to_base,
    unit_label,
)

# Things every kitchen has; they are not put on the list.
STAPLES = frozenset({"salz", "pfeffer", "salz_und_pfeffer", "wasser", "salt", "pepper", "water", "salt_and_pepper"})  # fmt: skip


@dataclass(slots=True)
class _Bucket:
    """Sum of one food in one unit family."""

    food: str
    food_key: str
    unit: str | None
    dimension: Dimension | None
    total: float = 0
    has_quantity: bool = False
    units: set[str | None] = field(default_factory=set)
    recipes: list[str] = field(default_factory=list)

    def add(self, line: IngredientLine, recipe_name: str) -> None:
        if line.quantity is not None:
            # For ranges, buy the upper bound.
            quantity = line.quantity_max or line.quantity
            base, _ = to_base(quantity, line.unit)
            self.total += base
            self.has_quantity = True
            self.units.add(line.unit)
        if recipe_name not in self.recipes:
            self.recipes.append(recipe_name)


def _bucket_key(line: IngredientLine) -> tuple[str, str]:
    if (
        line.unit
        and (info := UNITS.get(line.unit))
        and info.dimension is not Dimension.COUNT
    ):
        return line.food_key, info.dimension.value
    return line.food_key, line.unit or ""


def _format_item(
    bucket: _Bucket, language: str
) -> tuple[str, float | None, str | None]:
    if not bucket.has_quantity:
        return bucket.food, None, None
    quantity, unit = bucket.total, bucket.unit
    if bucket.dimension is not None:
        if len(bucket.units) == 1 and (only := next(iter(bucket.units))) in UNITS:
            # All recipes use the same unit (e.g. EL): keep it.
            quantity, unit = bucket.total / UNITS[only].factor, only
            if unit in ("g", "ml") and quantity >= 1000:
                quantity, unit = best_unit(bucket.total, bucket.dimension)
        else:
            quantity, unit = best_unit(bucket.total, bucket.dimension)
    parts = [format_quantity(quantity, unit, language)]
    if unit:
        parts.append(unit_label(unit, quantity, language))
    parts.append(bucket.food)
    return " ".join(parts), quantity, unit


def build_shopping_items(
    entries: Iterable[MealPlanEntry],
    recipes: dict[str, Recipe],
    *,
    default_servings: float,
    language: str,
) -> list[ShoppingItem]:
    """Return merged, aisle-sorted shopping items for plan entries.

    Entries that eat leftovers, are already cooked or skipped, or have no
    recipe are ignored. Optional ingredients and staples are left out.
    """
    buckets: dict[tuple[str, str], _Bucket] = {}
    for entry in entries:
        if entry.status is not MealStatus.PLANNED or entry.leftovers_from:
            continue
        if entry.recipe_id is None or (recipe := recipes.get(entry.recipe_id)) is None:
            continue
        servings = entry.servings or default_servings
        if entry.cook_double:
            servings *= 2
        for line in scale_ingredients(recipe, servings):
            if line.optional or line.food_key in STAPLES or not line.food_key:
                continue
            key = _bucket_key(line)
            if (bucket := buckets.get(key)) is None:
                dim = dimension(line.unit)
                bucket = buckets[key] = _Bucket(
                    food=line.food,
                    food_key=line.food_key,
                    unit=line.unit,
                    dimension=None if dim is Dimension.COUNT else dim,
                )
            bucket.add(line, recipe.name)

    items: list[ShoppingItem] = []
    for bucket in buckets.values():
        summary, quantity, unit = _format_item(bucket, language)
        label = "Für" if language.startswith("de") else "For"
        items.append(
            ShoppingItem(
                summary=summary,
                food_key=bucket.food_key,
                quantity=quantity,
                unit=unit,
                aisle=classify_aisle(bucket.food_key).value,
                description=f"{label}: {', '.join(bucket.recipes)}",
                generated=True,
                sources=list(bucket.recipes),
            )
        )
    return sort_by_aisle(items)


def sort_by_aisle(
    items: list[ShoppingItem], order: Iterable[Aisle] = DEFAULT_AISLE_ORDER
) -> list[ShoppingItem]:
    """Sort items by aisle, then by name."""
    rank = {aisle.value: pos for pos, aisle in enumerate(order)}
    return sorted(
        items,
        key=lambda i: (
            rank.get(i.aisle, len(rank)),
            i.food_key or i.summary.casefold(),
        ),
    )


def merge_generated(
    current: list[ShoppingItem], generated: list[ShoppingItem]
) -> list[ShoppingItem]:
    """Replace previously generated items with new ones, keep manual items."""
    manual = [i for i in current if not i.generated]
    return manual + generated


def manual_item(text: str) -> ShoppingItem:
    """Create a shopping item from free text, e.g. ``2 l Milch``."""
    line = parse_ingredient(text)
    aisle = classify_aisle(line.food_key) if line.food_key else Aisle.OTHER
    return ShoppingItem(
        summary=text.strip(),
        food_key=line.food_key,
        quantity=line.quantity,
        unit=line.unit,
        aisle=aisle.value,
    )
