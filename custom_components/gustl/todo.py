"""Shopping list as a to-do entity."""

from __future__ import annotations

from datetime import date, datetime
from typing import override

from homeassistant.components.todo import (
    TodoItem,
    TodoItemStatus,
    TodoListEntity,
    TodoListEntityFeature,
)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import DOMAIN
from .data import GustlConfigEntry
from .entity import GustlEntity
from .models import ShoppingItem, ShoppingStatus
from .shopping import manual_item
from .storage import NotFoundError, ShoppingRepository

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GustlConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the shopping list."""
    async_add_entities([GustlShoppingList(entry), GustlPantryList(entry)])


def _to_todo(item: ShoppingItem) -> TodoItem:
    return TodoItem(
        uid=item.uid,
        summary=item.summary,
        description=item.description,
        due=item.due,
        status=(
            TodoItemStatus.COMPLETED
            if item.status is ShoppingStatus.COMPLETED
            else TodoItemStatus.NEEDS_ACTION
        ),
    )


def _status(status: TodoItemStatus | None) -> ShoppingStatus:
    if status == TodoItemStatus.COMPLETED:
        return ShoppingStatus.COMPLETED
    return ShoppingStatus.NEEDS_ACTION


def _due(value: date | datetime | None) -> date | None:
    if isinstance(value, datetime):
        return value.date()
    return value


class _GustlItemList(GustlEntity, TodoListEntity):
    """A list of food items: the shopping list or the pantry."""

    _attr_supported_features = (
        TodoListEntityFeature.CREATE_TODO_ITEM
        | TodoListEntityFeature.UPDATE_TODO_ITEM
        | TodoListEntityFeature.DELETE_TODO_ITEM
        | TodoListEntityFeature.MOVE_TODO_ITEM
        | TodoListEntityFeature.SET_DESCRIPTION_ON_ITEM
    )
    _repository: ShoppingRepository

    @override
    async def async_added_to_hass(self) -> None:
        """Follow changes of the list."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self._repository.async_add_listener(self.async_write_ha_state)
        )

    @property
    @override
    def todo_items(self) -> list[TodoItem]:
        """Return the items."""
        return [_to_todo(item) for item in self._repository.items]

    @override
    async def async_create_todo_item(self, item: TodoItem) -> None:
        """Add an item; quantity, unit and aisle are read from the text."""
        new = manual_item(item.summary or "")
        new.description = item.description
        new.status = _status(item.status)
        new.due = _due(item.due)
        self._repository.async_add(new)

    @override
    async def async_update_todo_item(self, item: TodoItem) -> None:
        """Update an item."""
        current = self._get(item.uid)
        was_open = current.status is ShoppingStatus.NEEDS_ACTION
        if item.summary is not None and item.summary != current.summary:
            replacement = manual_item(item.summary)
            current.summary = replacement.summary
            current.food_key = replacement.food_key
            current.quantity = replacement.quantity
            current.unit = replacement.unit
            current.aisle = replacement.aisle
        current.description = item.description
        current.status = _status(item.status)
        current.due = _due(item.due)
        self._repository.async_update(current)
        if was_open and current.status is ShoppingStatus.COMPLETED:
            self._checked_off(current)

    def _checked_off(self, item: ShoppingItem) -> None:
        """Handle an item that was just checked off."""

    @override
    async def async_delete_todo_items(self, uids: list[str]) -> None:
        """Delete items."""
        try:
            self._repository.async_delete(uids)
        except NotFoundError as err:
            raise self._not_found(str(err.args[0])) from err

    @override
    async def async_move_todo_item(
        self, uid: str, previous_uid: str | None = None
    ) -> None:
        """Move an item."""
        try:
            self._repository.async_move(uid, previous_uid)
        except NotFoundError as err:
            raise self._not_found(str(err.args[0])) from err

    def _get(self, uid: str | None) -> ShoppingItem:
        try:
            return self._repository.get(uid or "")
        except NotFoundError as err:
            raise self._not_found(uid or "") from err

    @staticmethod
    def _not_found(uid: str) -> ServiceValidationError:
        return ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="item_not_found",
            translation_placeholders={"uid": uid},
        )


class GustlShoppingList(_GustlItemList):
    """The household shopping list."""

    def __init__(self, entry: GustlConfigEntry) -> None:
        """Initialize."""
        super().__init__(entry, "shopping_list")
        self._repository = self._data.shopping

    @override
    def _checked_off(self, item: ShoppingItem) -> None:
        """Put bought food into the pantry (if enabled)."""
        if not self._data.settings.shopping_to_pantry:
            return
        self._data.pantry.async_add(
            ShoppingItem(
                summary=item.summary,
                food_key=item.food_key,
                quantity=item.quantity,
                unit=item.unit,
                aisle=item.aisle,
            )
        )


class GustlPantryList(_GustlItemList):
    """Food at home; the due date is the best-before date."""

    _attr_supported_features = (
        TodoListEntityFeature.CREATE_TODO_ITEM
        | TodoListEntityFeature.UPDATE_TODO_ITEM
        | TodoListEntityFeature.DELETE_TODO_ITEM
        | TodoListEntityFeature.MOVE_TODO_ITEM
        | TodoListEntityFeature.SET_DESCRIPTION_ON_ITEM
        | TodoListEntityFeature.SET_DUE_DATE_ON_ITEM
    )

    def __init__(self, entry: GustlConfigEntry) -> None:
        """Initialize."""
        super().__init__(entry, "pantry")
        self._repository = self._data.pantry
