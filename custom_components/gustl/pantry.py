"""Take what a recipe used out of the pantry."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import date
from typing import TYPE_CHECKING, Any

from .models import IngredientLine, ShoppingItem, ShoppingStatus
from .recipes.ingredients import format_quantity, parse_ingredient
from .recipes.units import to_base, unit_label
from .shopping import STAPLES, _bucket_key

if TYPE_CHECKING:
    from .storage import PantryRepository


@dataclass(frozen=True, slots=True)
class PantryChange:
    """What happens to one pantry item."""

    uid: str
    before: str
    after: ShoppingItem | None  # None: used up

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible dict."""
        return {
            "uid": self.uid,
            "before": self.before,
            "after": self.after.summary if self.after else None,
        }


def _summary(item: ShoppingItem, quantity: float, language: str) -> str:
    food = parse_ingredient(item.summary).food or item.summary
    parts = [format_quantity(quantity, item.unit, language)]
    if item.unit:
        parts.append(unit_label(item.unit, quantity, language))
    parts.append(food)
    return " ".join(parts)


def consume(
    lines: Iterable[IngredientLine], pantry: Iterable[ShoppingItem], language: str
) -> list[PantryChange]:
    """Return how the pantry changes when ``lines`` are cooked.

    Only items with a quantity in the same unit family as the ingredient are
    reduced; items that reach zero are used up. Items without a quantity, staples
    and optional ingredients are left alone, because Gustl cannot know how much is
    left.
    """
    open_items = sorted(
        (
            i
            for i in pantry
            if i.status is ShoppingStatus.NEEDS_ACTION
            and i.food_key
            and i.quantity is not None
        ),
        key=lambda i: i.due or date.max,
    )
    remaining = {i.uid: i.quantity for i in open_items}
    changed: dict[str, PantryChange] = {}
    for line in lines:
        if (
            line.optional
            or not line.food_key
            or line.food_key in STAPLES
            or line.quantity is None
        ):
            continue
        family = _bucket_key(line.food_key, line.unit)
        needed, _ = to_base(line.quantity_max or line.quantity, line.unit)
        for item in open_items:
            left = remaining[item.uid]
            if left is None or left <= 0:
                continue
            if _bucket_key(item.food_key, item.unit) != family:
                continue
            factor = to_base(1.0, item.unit)[0]
            have = to_base(left, item.unit)[0]
            take = min(have, needed)
            needed -= take
            left = (have - take) / factor
            remaining[item.uid] = left
            changed[item.uid] = PantryChange(
                uid=item.uid,
                before=item.summary,
                after=None
                if left <= 1e-9
                else replace(
                    item,
                    quantity=round(left, 3),
                    summary=_summary(item, round(left, 3), language),
                ),
            )
            if needed <= 1e-9:
                break
    return list(changed.values())


def apply(repository: PantryRepository, changes: Iterable[PantryChange]) -> None:
    """Save the changes to the pantry."""
    used_up = []
    for change in changes:
        if change.after is None:
            used_up.append(change.uid)
        else:
            repository.async_update(change.after)
    if used_up:
        repository.async_delete(used_up)
