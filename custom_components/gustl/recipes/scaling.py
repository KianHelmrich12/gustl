"""Scale recipes to another number of servings."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..models import IngredientLine, Recipe


def scale_ingredients(recipe: Recipe, servings: float) -> list[IngredientLine]:
    """Return the ingredients of a recipe scaled to ``servings``."""
    if servings <= 0:
        raise ValueError("servings must be positive")
    factor = servings / recipe.servings if recipe.servings else 1
    return [scale_line(line, factor) for line in recipe.ingredients]


def scale_line(line: IngredientLine, factor: float) -> IngredientLine:
    """Return a copy of an ingredient line with its quantity scaled."""
    return replace(
        line,
        quantity=None if line.quantity is None else line.quantity * factor,
        quantity_max=None if line.quantity_max is None else line.quantity_max * factor,
    )
