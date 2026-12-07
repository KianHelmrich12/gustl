"""Tests for the Gustl actions."""

from datetime import date

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant.common import MockConfigEntry, async_capture_events
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.gustl.const import DOMAIN
from custom_components.gustl.fetch import FetchError, validate_url
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError

URL = "https://blog.example/zucchini-feta-pasta/"


@pytest.fixture(autouse=True)
def _freeze(freezer: FrozenDateTimeFactory) -> None:
    freezer.move_to("2026-12-07T10:00:00+01:00")


async def _call(
    hass: HomeAssistant,
    service: str,
    data: dict | None = None,
    *,
    response: bool = True,
):
    return await hass.services.async_call(
        DOMAIN, service, data or {}, blocking=True, return_response=response
    )


async def _create(
    hass: HomeAssistant, name: str, ingredients: list[str], **extra
) -> str:
    result = await _call(
        hass, "create_recipe", {"name": name, "ingredients": ingredients, **extra}
    )
    return result["recipe"]["id"]


async def test_import_recipe(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    jsonld_page: str,
) -> None:
    aioclient_mock.get(
        URL, text=jsonld_page, headers={"Content-Type": "text/html; charset=utf-8"}
    )
    result = await _call(hass, "import_recipe", {"url": URL})
    assert result["created"] is True
    recipe = result["recipe"]
    assert recipe["name"] == "Zucchini-Feta-Pasta"
    assert recipe["source"] == {"origin": "url", "url": URL, "name": "Anna Beispiel"}
    assert recipe["ingredients_text"][0] == "400 g Spaghetti"

    # The same URL again returns the stored recipe without downloading.
    result = await _call(hass, "import_recipe", {"url": URL})
    assert result["created"] is False
    assert aioclient_mock.call_count == 1

    # ...unless an update is asked for; id and own notes are kept.
    await _call(
        hass, "update_recipe", {"recipe_id": recipe["id"], "notes": "Mit Minze"}
    )
    result = await _call(hass, "import_recipe", {"url": URL, "update_existing": True})
    assert result["created"] is False
    assert result["recipe"]["id"] == recipe["id"]
    assert result["recipe"]["notes"] == "Mit Minze"
    assert len(init_integration.runtime_data.recipes.recipes) == 1


async def test_import_errors(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    aioclient_mock.get("https://down.example/", status=404)
    aioclient_mock.get(
        "https://plain.example/", text="<html><title>Kein Rezept</title></html>"
    )
    aioclient_mock.get("https://timeout.example/", exc=TimeoutError())
    aioclient_mock.get("https://huge.example/", text="x" * (5 * 1024 * 1024 + 10))

    for url, key in (
        ("https://down.example/", "fetch_failed"),
        ("https://timeout.example/", "fetch_failed"),
        ("https://huge.example/", "fetch_failed"),
        ("https://plain.example/", "no_recipe_found"),
    ):
        with pytest.raises(HomeAssistantError) as err:
            await _call(hass, "import_recipe", {"url": url})
        assert err.value.translation_key == key


async def test_recipe_crud_and_search(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    pasta = await _create(
        hass,
        "Zucchini-Pasta",
        ["400 g Nudeln", "2 Zucchini", "200 g Feta"],
        steps=["Nudeln 9 Minuten kochen.", "Bei 200 °C überbacken."],
        tags=["vegetarisch", "schnell"],
        total_minutes=25,
        servings=4,
    )
    await _create(
        hass, "Ofengemüse", ["1 kg Kartoffeln", "2 Zucchini"], total_minutes=60
    )

    recipe = (await _call(hass, "get_recipe", {"recipe_id": pasta, "servings": 2}))[
        "recipe"
    ]
    assert recipe["servings_shown"] == 2
    assert recipe["ingredients_text"] == ["200 g Nudeln", "1 Zucchini", "100 g Feta"]
    assert recipe["steps"][0]["duration_s"] == 540
    assert recipe["steps"][1]["temperature_c"] == 200

    async def names(**query) -> list[str]:
        return [
            r["name"] for r in (await _call(hass, "search_recipes", query))["recipes"]
        ]

    assert await names(ingredients=["zucchini"]) == ["Ofengemüse", "Zucchini-Pasta"]
    assert await names(ingredients=["Zucchini", "Feta"]) == ["Zucchini-Pasta"]
    assert await names(query="pasta") == ["Zucchini-Pasta"]
    assert await names(query="schnell") == ["Zucchini-Pasta"]
    assert await names(tags=["vegetarisch"]) == ["Zucchini-Pasta"]
    assert await names(max_minutes=30) == ["Zucchini-Pasta"]
    assert await names(query="Kuchen") == []

    updated = (
        await _call(
            hass,
            "update_recipe",
            {"recipe_id": pasta, "name": "Feta-Pasta", "tags": []},
        )
    )["recipe"]
    assert (updated["name"], updated["tags"]) == ("Feta-Pasta", [])

    await _call(
        hass, "set_meal", {"date": "2026-12-08", "slot": "dinner", "recipe_id": pasta}
    )
    await _call(hass, "delete_recipe", {"recipe_id": pasta}, response=False)
    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "get_recipe", {"recipe_id": pasta})
    assert err.value.translation_key == "recipe_not_found"
    meal = init_integration.runtime_data.plan.find(date(2026, 12, 8), "dinner")
    assert (meal.title, meal.recipe_id) == ("Feta-Pasta", None)


async def test_meal_plan(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    events = async_capture_events(hass, "gustl_plan_updated")
    dal = await _create(hass, "Dal", ["250 g Linsen"])
    meal = (
        await _call(
            hass, "set_meal", {"date": "2026-12-08", "slot": "dinner", "recipe_id": dal}
        )
    )["meal"]
    assert meal["title"] == "Dal"
    assert meal["recipe"]["name"] == "Dal"
    await _call(
        hass,
        "set_meal",
        {"date": "2026-12-09", "slot": "lunch", "recipe_id": dal, "leftovers": True},
    )
    await _call(
        hass,
        "set_meal",
        {"date": "2026-12-14", "slot": "dinner", "title": "Essen gehen"},
    )

    # Replacing a slot keeps one entry per slot.
    await _call(
        hass, "set_meal", {"date": "2026-12-14", "slot": "dinner", "title": "Pizza"}
    )

    plan = await _call(hass, "get_meal_plan")
    assert (plan["start_date"], plan["end_date"]) == ("2026-12-07", "2026-12-13")
    assert [m["title"] for m in plan["meals"]] == ["Dal", "Dal"]
    assert plan["meals"][0]["cook_double"] is True
    assert plan["meals"][1]["leftovers_from"] == meal["uid"]

    plan = await _call(
        hass, "get_meal_plan", {"start_date": "2026-12-14", "end_date": "2026-12-14"}
    )
    assert [m["title"] for m in plan["meals"]] == ["Pizza"]

    await _call(
        hass, "clear_meal", {"date": "2026-12-14", "slot": "dinner"}, response=False
    )
    await _call(
        hass, "clear_meal", {"date": "2026-12-15", "slot": "dinner"}, response=False
    )
    assert init_integration.runtime_data.plan.find(date(2026, 12, 14), "dinner") is None
    assert len(events) == 5

    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "set_meal", {"date": "2026-12-08", "slot": "lunch"})
    assert err.value.translation_key == "meal_needs_recipe_or_title"
    with pytest.raises(ServiceValidationError) as err:
        await _call(
            hass,
            "set_meal",
            {
                "date": "2026-12-08",
                "slot": "lunch",
                "title": "Toast",
                "leftovers": True,
            },
        )
    assert err.value.translation_key == "no_leftovers_source"
    with pytest.raises(ServiceValidationError) as err:
        await _call(
            hass,
            "get_meal_plan",
            {"start_date": "2026-12-10", "end_date": "2026-12-01"},
        )
    assert err.value.translation_key == "invalid_range"


async def test_generate_shopping_list(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    events = async_capture_events(hass, "gustl_shopping_list_generated")
    shopping = init_integration.runtime_data.shopping
    pasta = await _create(
        hass,
        "Pasta",
        [
            "400 g Nudeln",
            "2 Zehen Knoblauch",
            "1 EL Olivenöl",
            "Salz",
            "Chili nach Belieben",
        ],
        servings=4,
    )
    salad = await _create(
        hass,
        "Salat",
        ["1 Zehe Knoblauch", "2 EL Olivenöl", "1 kg Tomaten", "150 g Feta"],
        servings=2,
    )
    await _call(
        hass, "set_meal", {"date": "2026-12-08", "slot": "dinner", "recipe_id": pasta}
    )  # 2 servings
    await _call(
        hass,
        "set_meal",
        {"date": "2026-12-09", "slot": "dinner", "recipe_id": salad, "servings": 4},
    )
    await _call(
        hass,
        "set_meal",
        {"date": "2026-12-10", "slot": "dinner", "recipe_id": salad, "leftovers": True},
    )
    await _call(
        hass, "set_meal", {"date": "2026-12-20", "slot": "dinner", "recipe_id": pasta}
    )  # out of range

    await hass.services.async_call(
        "todo",
        "add_item",
        {"entity_id": "todo.gustl_einkaufsliste", "item": "Spülmittel"},
        blocking=True,
    )

    result = await _call(hass, "generate_shopping_list")
    summaries = [i["summary"] for i in result["items"]]
    # Salad: 4 servings, cooked double for the leftovers → factor 4.
    assert summaries == [
        "5 Zehen Knoblauch",
        "4 kg Tomaten",
        "600 g Feta",
        "200 g Nudeln",
        "8½ EL Olivenöl",
    ]
    assert result["items"][0]["description"] == "Für: Pasta, Salat"
    assert len(events) == 1

    # Manual items stay; generating again replaces the generated ones.
    result = await _call(
        hass,
        "generate_shopping_list",
        {"start_date": "2026-12-08", "end_date": "2026-12-08"},
    )
    assert [i["summary"] for i in result["items"]] == [
        "1 Zehe Knoblauch",
        "200 g Nudeln",
        "½ EL Olivenöl",
    ]
    assert [i.summary for i in shopping.items] == [
        "Spülmittel",
        "1 Zehe Knoblauch",
        "200 g Nudeln",
        "½ EL Olivenöl",
    ]


async def test_not_loaded(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    await hass.config_entries.async_unload(init_integration.entry_id)
    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "search_recipes")
    assert err.value.translation_key == "not_loaded"


async def test_import_rejects_unknown_charset_gracefully(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    jsonld_page: str,
) -> None:
    aioclient_mock.get(
        URL,
        content=jsonld_page.encode(),
        headers={"Content-Type": "text/html; charset=x-unknown"},
    )
    result = await _call(hass, "import_recipe", {"url": URL})
    assert result["recipe"]["name"] == "Zucchini-Feta-Pasta"


def test_validate_url() -> None:
    assert validate_url(" https://example.com/a ") == "https://example.com/a"
    for url in ("ftp://example.com", "/relative", "https://"):
        with pytest.raises(FetchError):
            validate_url(url)
