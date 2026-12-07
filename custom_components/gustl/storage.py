"""Persistence of Gustl data in Home Assistant's ``.storage`` folder.

Each kind of data has its own ``Store`` file, so editing the shopping list does
not rewrite the whole recipe collection. Repositories keep everything in memory
and save with a short delay.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from datetime import date
from typing import Any, TypedDict

from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    SAVE_DELAY,
    STORAGE_KEY_PANTRY,
    STORAGE_KEY_PLAN,
    STORAGE_KEY_RECIPES,
    STORAGE_KEY_SHOPPING,
    STORAGE_VERSION,
    Slot,
)
from .models import MealPlanEntry, Recipe, ShoppingItem, ShoppingStatus


class RecipesData(TypedDict):
    """Stored recipe collection."""

    recipes: list[dict[str, Any]]


class PlanData(TypedDict):
    """Stored meal plan."""

    entries: list[dict[str, Any]]


class ShoppingData(TypedDict):
    """Stored shopping list."""

    items: list[dict[str, Any]]


_SLOT_ORDER = {slot.value: index for index, slot in enumerate(Slot)}


class NotFoundError(KeyError):
    """An item with the given id does not exist."""


class _Repository:
    """Listener plumbing shared by all repositories."""

    def __init__(self) -> None:
        self._listeners: list[Callable[[], None]] = []
        self._dirty = False

    @callback
    def async_add_listener(self, listener: Callable[[], None]) -> CALLBACK_TYPE:
        """Call ``listener`` after every change. Return a function to remove it."""
        self._listeners.append(listener)

        @callback
        def remove() -> None:
            self._listeners.remove(listener)

        return remove

    @callback
    def _notify(self) -> None:
        for listener in list(self._listeners):
            listener()


class RecipeRepository(_Repository):
    """The recipe collection."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize."""
        super().__init__()
        self._store: Store[RecipesData] = Store(
            hass, STORAGE_VERSION, STORAGE_KEY_RECIPES, atomic_writes=True
        )
        self._recipes: dict[str, Recipe] = {}

    async def async_load(self) -> None:
        """Load recipes from storage."""
        data = await self._store.async_load()
        recipes = (Recipe.from_dict(r) for r in (data["recipes"] if data else []))
        self._recipes = {r.id: r for r in recipes}

    def _data(self) -> RecipesData:
        return {"recipes": [r.to_dict() for r in self._recipes.values()]}

    @callback
    def _changed(self) -> None:
        self._dirty = True
        self._store.async_delay_save(self._data, SAVE_DELAY)
        self._notify()

    async def async_flush(self) -> None:
        """Write pending changes now, e.g. before the entry is unloaded."""
        if self._dirty:
            await self._store.async_save(self._data())
            self._dirty = False

    @property
    def recipes(self) -> list[Recipe]:
        """Return all recipes, sorted by name."""
        return sorted(self._recipes.values(), key=lambda r: r.name.casefold())

    def get(self, recipe_id: str) -> Recipe:
        """Return a recipe by id."""
        try:
            return self._recipes[recipe_id]
        except KeyError as err:
            raise NotFoundError(recipe_id) from err

    def find_by_name(self, name: str) -> Recipe | None:
        """Return the recipe with exactly this name (case-insensitive)."""
        wanted = name.strip().casefold()
        return next(
            (r for r in self._recipes.values() if r.name.casefold() == wanted), None
        )

    def find_by_source_url(self, url: str) -> Recipe | None:
        """Return the recipe imported from this URL."""
        return next((r for r in self._recipes.values() if r.source.url == url), None)

    @callback
    def async_save(self, recipe: Recipe) -> Recipe:
        """Add or replace a recipe."""
        if recipe.id in self._recipes:
            recipe.updated_at = dt_util.utcnow()
        self._recipes[recipe.id] = recipe
        self._changed()
        return recipe

    @callback
    def async_delete(self, recipe_id: str) -> None:
        """Delete a recipe."""
        if self._recipes.pop(recipe_id, None) is None:
            raise NotFoundError(recipe_id)
        self._changed()

    def search(
        self,
        *,
        query: str | None = None,
        ingredients: Iterable[str] = (),
        tags: Iterable[str] = (),
        max_minutes: int | None = None,
        limit: int = 20,
    ) -> list[Recipe]:
        """Search recipes. All given criteria must match."""
        query_cf = (query or "").strip().casefold()
        wanted_ingredients = [i.strip().casefold() for i in ingredients if i.strip()]
        wanted_tags = {t.strip().casefold() for t in tags if t.strip()}
        results: list[tuple[int, Recipe]] = []
        for recipe in self._recipes.values():
            score = 0
            if query_cf:
                if query_cf in recipe.name.casefold():
                    score += 3
                elif query_cf in (recipe.description or "").casefold() or any(
                    query_cf in t.casefold() for t in recipe.tags
                ):
                    score += 1
                else:
                    continue
            if wanted_ingredients:
                foods = [
                    f"{i.food} {i.food_key}".casefold() for i in recipe.ingredients
                ]
                if not all(any(w in f for f in foods) for w in wanted_ingredients):
                    continue
                score += len(wanted_ingredients)
            if wanted_tags and not wanted_tags <= {t.casefold() for t in recipe.tags}:
                continue
            if max_minutes is not None:
                duration = recipe.duration_minutes
                if duration is None or duration > max_minutes:
                    continue
            results.append((score, recipe))
        results.sort(key=lambda sr: (-sr[0], sr[1].name.casefold()))
        return [r for _, r in results[:limit]]


class PlanRepository(_Repository):
    """The meal plan."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize."""
        super().__init__()
        self._store: Store[PlanData] = Store(hass, STORAGE_VERSION, STORAGE_KEY_PLAN)
        self._entries: dict[str, MealPlanEntry] = {}

    async def async_load(self) -> None:
        """Load the plan from storage."""
        data = await self._store.async_load()
        entries = (
            MealPlanEntry.from_dict(e) for e in (data["entries"] if data else [])
        )
        self._entries = {e.uid: e for e in entries}

    def _data(self) -> PlanData:
        return {"entries": [e.to_dict() for e in self._entries.values()]}

    @callback
    def _changed(self) -> None:
        self._dirty = True
        self._store.async_delay_save(self._data, SAVE_DELAY)
        self._notify()

    async def async_flush(self) -> None:
        """Write pending changes now, e.g. before the entry is unloaded."""
        if self._dirty:
            await self._store.async_save(self._data())
            self._dirty = False

    def get(self, uid: str) -> MealPlanEntry:
        """Return an entry by uid."""
        try:
            return self._entries[uid]
        except KeyError as err:
            raise NotFoundError(uid) from err

    def between(self, start: date, end: date) -> list[MealPlanEntry]:
        """Return entries with ``start <= day <= end``, in time order."""
        return sorted(
            (e for e in self._entries.values() if start <= e.day <= end),
            key=lambda e: (e.day, _SLOT_ORDER.get(e.slot, len(_SLOT_ORDER)), e.slot),
        )

    def find(self, day: date, slot: str) -> MealPlanEntry | None:
        """Return the entry of a slot on a day."""
        return next(
            (e for e in self._entries.values() if e.day == day and e.slot == slot),
            None,
        )

    @callback
    def async_save(self, entry: MealPlanEntry) -> MealPlanEntry:
        """Add or replace an entry. An existing entry in the same slot is replaced."""
        if (existing := self.find(entry.day, entry.slot)) and existing.uid != entry.uid:
            del self._entries[existing.uid]
        self._entries[entry.uid] = entry
        self._changed()
        return entry

    @callback
    def async_delete(self, uid: str) -> MealPlanEntry:
        """Delete an entry."""
        if (entry := self._entries.pop(uid, None)) is None:
            raise NotFoundError(uid)
        self._changed()
        return entry

    @callback
    def async_remove_recipe(self, recipe_id: str) -> None:
        """Turn plan entries of a deleted recipe into free-text entries."""
        changed = False
        for entry in self._entries.values():
            if entry.recipe_id == recipe_id:
                entry.recipe_id = None
                changed = True
        if changed:
            self._changed()


class ShoppingRepository(_Repository):
    """The shopping list (or the pantry). Items keep their order."""

    def __init__(self, hass: HomeAssistant, key: str = STORAGE_KEY_SHOPPING) -> None:
        """Initialize."""
        super().__init__()
        self._store: Store[ShoppingData] = Store(hass, STORAGE_VERSION, key)
        self._items: list[ShoppingItem] = []

    async def async_load(self) -> None:
        """Load the list from storage."""
        data = await self._store.async_load()
        self._items = [
            ShoppingItem.from_dict(i) for i in (data["items"] if data else [])
        ]

    def _data(self) -> ShoppingData:
        return {"items": [i.to_dict() for i in self._items]}

    @callback
    def _changed(self) -> None:
        self._dirty = True
        self._store.async_delay_save(self._data, SAVE_DELAY)
        self._notify()

    async def async_flush(self) -> None:
        """Write pending changes now, e.g. before the entry is unloaded."""
        if self._dirty:
            await self._store.async_save(self._data())
            self._dirty = False

    @property
    def items(self) -> list[ShoppingItem]:
        """Return the items in list order."""
        return list(self._items)

    def get(self, uid: str) -> ShoppingItem:
        """Return an item by uid."""
        for item in self._items:
            if item.uid == uid:
                return item
        raise NotFoundError(uid)

    @callback
    def async_add(self, item: ShoppingItem, *, index: int | None = None) -> None:
        """Add an item, by default at the end."""
        if index is None:
            self._items.append(item)
        else:
            self._items.insert(index, item)
        self._changed()

    @callback
    def async_update(self, item: ShoppingItem) -> None:
        """Replace an item with the same uid."""
        for pos, current in enumerate(self._items):
            if current.uid == item.uid:
                self._items[pos] = item
                self._changed()
                return
        raise NotFoundError(item.uid)

    @callback
    def async_delete(self, uids: Iterable[str]) -> None:
        """Delete items."""
        wanted = set(uids)
        missing = wanted - {i.uid for i in self._items}
        if missing:
            raise NotFoundError(next(iter(missing)))
        self._items = [i for i in self._items if i.uid not in wanted]
        self._changed()

    @callback
    def async_move(self, uid: str, previous_uid: str | None) -> None:
        """Move an item after ``previous_uid``, or to the top."""
        item = self.get(uid)
        self._items.remove(item)
        if previous_uid is None:
            self._items.insert(0, item)
        else:
            prev = self.get(previous_uid)
            self._items.insert(self._items.index(prev) + 1, item)
        self._changed()

    @callback
    def async_replace(self, items: list[ShoppingItem]) -> None:
        """Replace the whole list."""
        self._items = list(items)
        self._changed()

    def open_items(self) -> list[ShoppingItem]:
        """Return items that are not checked off."""
        return [i for i in self._items if i.status is ShoppingStatus.NEEDS_ACTION]


class PantryRepository(ShoppingRepository):
    """What is at home, with best-before dates."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize."""
        super().__init__(hass, STORAGE_KEY_PANTRY)

    def expiring(self, today: date, days: int) -> list[ShoppingItem]:
        """Return open items whose best-before date is within ``days`` days."""
        return sorted(
            (
                i
                for i in self.open_items()
                if i.due is not None and (i.due - today).days <= days
            ),
            key=lambda i: i.due or today,
        )
