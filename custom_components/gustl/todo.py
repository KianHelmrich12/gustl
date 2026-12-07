"""Shopping list as a to-do entity."""

from __future__ import annotations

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
from .storage import NotFoundError

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GustlConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the shopping list."""
    async_add_entities([GustlShoppingList(entry)])


def _to_todo(item: ShoppingItem) -> TodoItem:
    return TodoItem(
        uid=item.uid,
        summary=item.summary,
        description=item.description,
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


class GustlShoppingList(GustlEntity, TodoListEntity):
    """The household shopping list."""

    _attr_supported_features = (
        TodoListEntityFeature.CREATE_TODO_ITEM
        | TodoListEntityFeature.UPDATE_TODO_ITEM
        | TodoListEntityFeature.DELETE_TODO_ITEM
        | TodoListEntityFeature.MOVE_TODO_ITEM
        | TodoListEntityFeature.SET_DESCRIPTION_ON_ITEM
    )

    def __init__(self, entry: GustlConfigEntry) -> None:
        """Initialize."""
        super().__init__(entry, "shopping_list")

    @override
    async def async_added_to_hass(self) -> None:
        """Follow changes of the list."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self._data.shopping.async_add_listener(self.async_write_ha_state)
        )

    @property
    @override
    def todo_items(self) -> list[TodoItem]:
        """Return the items."""
        return [_to_todo(item) for item in self._data.shopping.items]

    @override
    async def async_create_todo_item(self, item: TodoItem) -> None:
        """Add an item; quantity, unit and aisle are read from the text."""
        new = manual_item(item.summary or "")
        new.description = item.description
        new.status = _status(item.status)
        self._data.shopping.async_add(new)

    @override
    async def async_update_todo_item(self, item: TodoItem) -> None:
        """Update an item."""
        current = self._get(item.uid)
        if item.summary is not None and item.summary != current.summary:
            replacement = manual_item(item.summary)
            current.summary = replacement.summary
            current.food_key = replacement.food_key
            current.quantity = replacement.quantity
            current.unit = replacement.unit
            current.aisle = replacement.aisle
        current.description = item.description
        current.status = _status(item.status)
        self._data.shopping.async_update(current)

    @override
    async def async_delete_todo_items(self, uids: list[str]) -> None:
        """Delete items."""
        try:
            self._data.shopping.async_delete(uids)
        except NotFoundError as err:
            raise self._not_found(str(err.args[0])) from err

    @override
    async def async_move_todo_item(
        self, uid: str, previous_uid: str | None = None
    ) -> None:
        """Move an item."""
        try:
            self._data.shopping.async_move(uid, previous_uid)
        except NotFoundError as err:
            raise self._not_found(str(err.args[0])) from err

    def _get(self, uid: str | None) -> ShoppingItem:
        try:
            return self._data.shopping.get(uid or "")
        except NotFoundError as err:
            raise self._not_found(uid or "") from err

    @staticmethod
    def _not_found(uid: str) -> ServiceValidationError:
        return ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="item_not_found",
            translation_placeholders={"uid": uid},
        )
