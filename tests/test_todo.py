"""Tests for the shopping list."""

import pytest
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import WebSocketGenerator

from custom_components.gustl.models import ShoppingItem, ShoppingStatus
from homeassistant.components.todo import TodoItem
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError

ENTITY = "todo.gustl_einkaufsliste"


async def _items(hass: HomeAssistant) -> list[dict]:
    result = await hass.services.async_call(
        "todo", "get_items", {"entity_id": ENTITY}, blocking=True, return_response=True
    )
    return result[ENTITY]["items"]


async def test_add_update_remove(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    shopping = init_integration.runtime_data.shopping
    await hass.services.async_call(
        "todo",
        "add_item",
        {"entity_id": ENTITY, "item": "2 l Milch", "description": "Bio"},
        blocking=True,
    )
    await hass.services.async_call(
        "todo", "add_item", {"entity_id": ENTITY, "item": "Spülmittel"}, blocking=True
    )
    assert hass.states.get(ENTITY).state == "2"

    milk = shopping.items[0]
    assert (milk.quantity, milk.unit, milk.food_key, milk.aisle) == (
        2,
        "l",
        "milch",
        "dairy",
    )
    assert (await _items(hass))[0]["description"] == "Bio"

    await hass.services.async_call(
        "todo",
        "update_item",
        {
            "entity_id": ENTITY,
            "item": milk.uid,
            "rename": "500 g Feta",
            "status": "completed",
        },
        blocking=True,
    )
    feta = shopping.get(milk.uid)
    assert (feta.summary, feta.unit, feta.status) == (
        "500 g Feta",
        "g",
        ShoppingStatus.COMPLETED,
    )
    assert hass.states.get(ENTITY).state == "1"

    await hass.services.async_call(
        "todo",
        "remove_item",
        {"entity_id": ENTITY, "item": ["500 g Feta"]},
        blocking=True,
    )
    assert [i["summary"] for i in await _items(hass)] == ["Spülmittel"]


async def test_move(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    hass_ws_client: WebSocketGenerator,
) -> None:
    shopping = init_integration.runtime_data.shopping
    for name in ("A", "B", "C"):
        shopping.async_add(ShoppingItem(summary=name))
    a, b, c = (i.uid for i in shopping.items)
    client = await hass_ws_client(hass)

    await client.send_json_auto_id(
        {"type": "todo/item/move", "entity_id": ENTITY, "uid": c}
    )
    assert (await client.receive_json())["success"]
    await client.send_json_auto_id(
        {"type": "todo/item/move", "entity_id": ENTITY, "uid": a, "previous_uid": b}
    )
    assert (await client.receive_json())["success"]
    assert [i.summary for i in shopping.items] == ["C", "B", "A"]

    await client.send_json_auto_id(
        {"type": "todo/item/move", "entity_id": ENTITY, "uid": "nope"}
    )
    response = await client.receive_json()
    assert not response["success"]


async def test_errors(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    entity = hass.data["todo"].get_entity(ENTITY)
    with pytest.raises(ServiceValidationError):
        await entity.async_delete_todo_items(["missing"])
    with pytest.raises(ServiceValidationError):
        await entity.async_update_todo_item(TodoItem(uid="missing", summary="x"))
