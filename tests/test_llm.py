"""Tests for the Assist tools."""

from datetime import date

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant.common import MockConfigEntry, MockUser
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.gustl.const import DOMAIN, ConfKey
from custom_components.gustl.llm import build_prompt
from homeassistant.core import Context, HomeAssistant
from homeassistant.helpers import llm
from homeassistant.setup import async_setup_component


@pytest.fixture(autouse=True)
def _freeze(freezer: FrozenDateTimeFactory) -> None:
    freezer.move_to("2026-12-07T10:00:00+01:00")


def _context(user_id: str | None = None) -> llm.LLMContext:
    return llm.LLMContext(
        platform="test",
        context=Context(user_id=user_id),
        language="de",
        assistant="conversation",
        device_id=None,
    )


async def _api(
    hass: HomeAssistant, api_id: str = llm.LLM_API_ASSIST
) -> llm.APIInstance:
    assert await async_setup_component(hass, "homeassistant", {})
    assert await async_setup_component(hass, "llm", {})
    return await llm.async_get_api(hass, api_id, _context())


async def _tool(api: llm.APIInstance, name: str, /, **args) -> llm.ToolResult:
    return await api.async_call_tool(llm.ToolInput(f"{DOMAIN}__{name}", args))


async def _recipe(
    hass: HomeAssistant, name: str, ingredients: list[str], **extra
) -> str:
    result = await hass.services.async_call(
        DOMAIN,
        "create_recipe",
        {"name": name, "ingredients": ingredients, **extra},
        blocking=True,
        return_response=True,
    )
    return result["recipe"]["id"]


async def test_tools_registered(
    hass: HomeAssistant, init_integration: MockConfigEntry, hass_admin_user: MockUser
) -> None:
    api = await _api(hass)
    names = {tool.name for tool in api.tools}
    assert {
        "gustl__search_recipes",
        "gustl__get_recipe",
        "gustl__suggest_meal",
        "gustl__get_meal_plan",
        "gustl__set_meal",
        "gustl__plan_meals",
        "gustl__add_to_shopping_list",
    } <= names
    assert all(t.integration == DOMAIN for t in api.tools if t.name.startswith("gustl"))
    assert "Today is Monday, 2026-12-07." in api.api_prompt
    assert "Tomorrow is 2026-12-08." in api.api_prompt
    assert "Friday 2026-12-11" in api.api_prompt
    assert "without markdown" in api.api_prompt
    assert {"gustl__get_shopping_list", "gustl__missing_ingredients"} <= names

    # Not offered to the Home Assistant API.
    other = await llm.async_get_api(
        hass, llm.LLM_API_HOME_ASSISTANT, _context(hass_admin_user.id)
    )
    assert not any(t.name.startswith("gustl") for t in other.tools)


async def test_tools_opt_out_and_unloaded(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    hass.config_entries.async_update_entry(
        init_integration, options={**init_integration.options, ConfKey.LLM_TOOLS: False}
    )
    await hass.config_entries.async_reload(init_integration.entry_id)
    api = await _api(hass)
    assert not any(t.name.startswith("gustl") for t in api.tools)

    hass.config_entries.async_update_entry(
        init_integration, options={**init_integration.options, ConfKey.LLM_TOOLS: True}
    )
    await hass.config_entries.async_reload(init_integration.entry_id)
    api = await llm.async_get_api(hass, llm.LLM_API_ASSIST, _context())
    tool = next(t for t in api.tools if t.name == "gustl__search_recipes")
    await hass.config_entries.async_unload(init_integration.entry_id)
    result = await api.async_call_tool(llm.ToolInput(tool.name, {}))
    assert result.error
    assert result.data == {"error": "Gustl is not loaded"}


async def test_recipe_tools(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    curry = await _recipe(
        hass,
        "Gemüsecurry",
        ["1 Zucchini", "400 ml Kokosmilch", "1 Zwiebel"],
        steps=["Zwiebel 5 Minuten anbraten."],
        servings=2,
        total_minutes=30,
    )
    await _recipe(hass, "Gemüsesuppe", ["2 Karotten", "1 Zwiebel"], total_minutes=60)
    await _recipe(hass, "Pfannkuchen", ["200 g Mehl", "3 Eier", "Milch"])
    await _recipe(hass, "Hähnchencurry", ["1 Zucchini", "400 g Hähnchen"])
    api = await _api(hass)

    result = await _tool(api, "search_recipes", query="gemüse", max_minutes=40)
    assert [r["name"] for r in result.data["recipes"]] == ["Gemüsecurry"]
    result = await _tool(api, "search_recipes", max_minutes="viele")
    assert result.error
    assert result.data["error"].startswith("Invalid arguments")

    result = await _tool(api, "get_recipe", recipe="gemüsecury", servings=4)
    recipe = result.data["recipe"]
    assert recipe["id"] == curry
    assert recipe["ingredients_text"][1] == "800 ml Kokosmilch"
    assert recipe["steps"] == ["Zwiebel 5 Minuten anbraten."]
    result = await _tool(api, "get_recipe", recipe=curry)
    assert result.data["recipe"]["servings_shown"] == 2
    result = await _tool(api, "get_recipe", recipe="Gemüse")
    assert result.error
    assert set(result.data["similar"]) == {"Gemüsecurry", "Gemüsesuppe"}
    result = await _tool(api, "get_recipe", recipe="Pfannkuchen")
    assert result.data["recipe"]["name"] == "Pfannkuchen"
    result = await _tool(api, "get_recipe", recipe="Lasagne")
    assert result.data == {"error": "Recipe not found", "similar": []}

    result = await _tool(api, "suggest_meal", ingredients=["Zucchini", "Zwiebeln"])
    suggestions = result.data["suggestions"]
    # Hähnchencurry does not fit the vegetarian household.
    assert [s["recipe"] for s in suggestions] == ["Gemüsecurry", "Gemüsesuppe"]
    assert suggestions[0]["uses"] == ["Zucchini", "Zwiebeln"]
    assert suggestions[0]["missing"] == ["Kokosmilch"]
    result = await _tool(api, "suggest_meal", ingredients=["Zwiebel"], max_minutes=40)
    assert [s["recipe"] for s in result.data["suggestions"]] == ["Gemüsecurry"]


async def test_plan_tools(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    await _recipe(hass, "Gemüsecurry", ["1 Zucchini"], total_minutes=30)
    await _recipe(hass, "Pasta", ["200 g Nudeln"], total_minutes=20)
    api = await _api(hass)

    result = await _tool(api, "set_meal", date="2026-12-07", recipe="gemüsecurry")
    assert result.data == {
        "planned": {
            "date": "2026-12-07",
            "slot": "dinner",
            "title": "Gemüsecurry",
            "leftovers": False,
        }
    }
    result = await _tool(
        api, "set_meal", date="2026-12-08", slot="lunch", recipe="Gemüsecurry",
        leftovers=True,
    )  # fmt: skip
    assert result.data["planned"]["leftovers"] is True
    result = await _tool(api, "set_meal", date="2026-12-09", recipe="Lasagne")
    assert result.error
    result = await _tool(
        api, "set_meal", date="2026-12-09", recipe="Lasagne", title="Lasagne",
        servings=4,
    )  # fmt: skip
    assert result.data["planned"]["title"] == "Lasagne"
    result = await _tool(
        api, "set_meal", date="2026-12-10", recipe="Pasta", leftovers=True
    )
    assert result.error  # no earlier Pasta to have leftovers from

    result = await _tool(api, "get_meal_plan", end_date="2026-12-09")
    assert [
        (m["date"], m["slot"], m["title"], m["leftovers"]) for m in result.data["meals"]
    ] == [
        ("2026-12-07", "dinner", "Gemüsecurry", False),
        ("2026-12-08", "lunch", "Gemüsecurry", True),
        ("2026-12-09", "dinner", "Lasagne", False),
    ]

    result = await _tool(api, "plan_meals", start_date="2026-12-10", days=1)
    # The curry was eaten this week, so only one meal can be planned.
    assert [(m["slot"], m["title"]) for m in result.data["meals"]] == [
        ("lunch", "Pasta")
    ]
    assert result.data["unfilled"] == [
        {"date": "2026-12-10", "slot": "dinner", "minutes": 30}
    ]
    result = await _tool(
        api, "plan_meals", days=1, wishes="Pasta", replace_planned=True
    )
    assert all(m["date"] == "2026-12-07" for m in result.data["meals"])


async def test_add_to_shopping_list(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    api = await _api(hass)
    result = await _tool(api, "add_to_shopping_list", items=["2 l Milch", " ", "Brot"])
    assert result.data == {"added": ["2 l Milch", "Brot"]}
    items = init_integration.runtime_data.shopping.items
    assert [(i.summary, i.quantity, i.unit) for i in items] == [
        ("2 l Milch", 2, "l"),
        ("Brot", None, None),
    ]


async def test_pantry_tools(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    await _recipe(hass, "Spinatpasta", ["200 g Spinat", "250 g Nudeln"])
    await _recipe(hass, "Reispfanne", ["200 g Reis", "1 Paprika"])
    api = await _api(hass)
    assert (await _tool(api, "suggest_meal")).data == {"suggestions": []}

    result = await _tool(
        api, "add_to_pantry", items=["500 g Spinat", " "], best_before="2026-12-08"
    )
    assert result.data == {"added": ["500 g Spinat"]}
    await _tool(api, "add_to_pantry", items=["Nudeln"])
    result = await _tool(api, "get_pantry")
    assert result.data["items"] == [
        {"item": "500 g Spinat", "best_before": "2026-12-08", "expires_soon": True},
        {"item": "Nudeln", "best_before": None, "expires_soon": False},
    ]
    result = await _tool(api, "suggest_meal")
    assert [s["recipe"] for s in result.data["suggestions"]] == ["Spinatpasta"]


async def test_cooking_tool(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    await _recipe(
        hass,
        "Pasta",
        ["200 g Nudeln"],
        steps=["Wasser aufsetzen.", "Nudeln 9 Minuten kochen.", "Abgießen."],
    )
    api = await _api(hass)
    result = await _tool(api, "cooking", action="status")
    assert result.data == {"error": "Nothing is being cooked"}
    result = await _tool(api, "cooking", action="start", recipe="Lasagne")
    assert result.error

    result = await _tool(api, "cooking", action="start", recipe="pasta", servings=4)
    assert result.data["step"] == 1
    assert result.data["ingredients"] == ["400 g Nudeln"]
    result = await _tool(api, "cooking", action="next")
    assert result.data["text"] == "Nudeln 9 Minuten kochen."
    assert result.data["timer_minutes"] == 9
    result = await _tool(api, "cooking", action="timer")
    assert result.data["timer_started"] is True
    assert hass.states.get("timer_list.gustl_kochtimer").state == "1"
    result = await _tool(api, "cooking", action="repeat")
    assert result.data["step"] == 2
    assert "ingredients" not in result.data
    result = await _tool(api, "cooking", action="goto")
    assert result.error
    result = await _tool(api, "cooking", action="goto", step=3)
    assert result.data["text"] == "Abgießen."
    result = await _tool(api, "cooking", action="previous")
    assert result.data["step"] == 2
    result = await _tool(api, "cooking", action="finish")
    assert result.data == {"finished": True, "cooked": True}


async def test_create_recipe(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """A dish asked to be saved becomes a recipe, then it can be planned."""
    api = await _api(hass)
    result = await _tool(
        api,
        "create_recipe",
        name="Nudeln mit Pesto ",
        ingredients=["250 g Nudeln", "1 Glas Pesto"],
        steps=["Nudeln kochen.", "Mit Pesto mischen."],
        total_minutes=15,
    )
    assert result.data["created"] is True
    assert result.data["recipe"] == "Nudeln mit Pesto"
    recipes = init_integration.runtime_data.recipes.recipes
    assert [(r.name, r.total_minutes, len(r.steps)) for r in recipes] == [
        ("Nudeln mit Pesto", 15, 2)
    ]

    # The same name again does not make a second recipe.
    again = await _tool(
        api, "create_recipe", name="nudeln mit pesto", ingredients=["Nudeln"]
    )
    assert again.data == {
        "recipe": "Nudeln mit Pesto",
        "recipe_id": result.data["recipe_id"],
        "created": False,
    }

    planned = await _tool(api, "set_meal", date="2026-12-08", recipe="Nudeln mit Pesto")
    assert planned.data["planned"]["title"] == "Nudeln mit Pesto"
    entry = init_integration.runtime_data.plan.find(date(2026, 12, 8), "dinner")
    assert entry is not None
    assert entry.recipe_id == recipes[0].id


async def test_import_recipe_tool(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    jsonld_page: str,
) -> None:
    """A link is imported with the import action."""
    url = "https://rezepte.example/zucchini"
    aioclient_mock.get(
        url, text=jsonld_page, headers={"Content-Type": "text/html; charset=utf-8"}
    )
    api = await _api(hass)
    result = await _tool(api, "import_recipe", url=url)
    assert result.data["recipe"] == "Zucchini-Feta-Pasta"
    assert result.data["created"] is True
    failed = await _tool(api, "import_recipe", url="keine url")
    assert failed.error


def test_prompt_dates_and_slots(init_integration: MockConfigEntry) -> None:
    """Relative days are spelled out from today; only enabled slots are named."""
    prompt = build_prompt(init_integration.runtime_data, date(2026, 12, 11))
    assert "Today is Friday, 2026-12-11. Tomorrow is 2026-12-12." in prompt
    # The next six days, so every weekday name has exactly one date.
    assert (
        "Next days: Saturday 2026-12-12; Sunday 2026-12-13; Monday 2026-12-14; "
        "Tuesday 2026-12-15; Wednesday 2026-12-16; Thursday 2026-12-17."
    ) in prompt
    slots = ", ".join(s.value for s in init_integration.runtime_data.settings.slots)
    assert f"Meals of the day in the plan: {slots}." in prompt


async def test_meal_plan_for_one_slot(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """'What is for dinner on Friday?' asks for one day and one slot."""
    api = await _api(hass)
    await _tool(api, "set_meal", date="2026-12-11", slot="lunch", title="Suppe")
    await _tool(api, "set_meal", date="2026-12-11", slot="dinner", title="Pizza")
    result = await _tool(
        api,
        "get_meal_plan",
        start_date="2026-12-11",
        end_date="2026-12-11",
        slot="dinner",
    )
    assert result.data["meals"] == [
        {
            "date": "2026-12-11",
            "weekday": "Friday",
            "slot": "dinner",
            "title": "Pizza",
            "leftovers": False,
            "status": "planned",
        }
    ]
    result = await _tool(api, "get_meal_plan", slot="snack")
    assert result.error


async def test_missing_ingredients_and_shopping_list(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """'What do I need for lasagne?', then put it on the list."""
    await _recipe(
        hass,
        "Lasagne",
        [
            "500 g Hackfleisch",
            "250 g Lasagneplatten",
            "1 Zwiebel",
            "Salz",
            "Basilikum (optional)",
        ],
        servings=4,
    )
    data = init_integration.runtime_data
    api = await _api(hass)
    assert (await _tool(api, "get_shopping_list")).data == {"count": 0, "items": []}

    result = await _tool(api, "missing_ingredients", recipe="lasagne")
    assert result.data["pantry_empty"] is True
    assert result.data["already_on_shopping_list"] == []
    assert len(result.data["missing"]) == 3

    await _tool(api, "add_to_pantry", items=["Zwiebeln"])
    await _tool(api, "add_to_shopping_list", items=["Hackfleisch"])
    result = await _tool(api, "missing_ingredients", recipe="Lasagne", servings=2)
    assert result.data == {
        "recipe": "Lasagne",
        "servings": 2,
        "missing": ["125 g Lasagneplatten"],
        "already_on_shopping_list": ["250 g Hackfleisch"],
        "pantry_empty": False,
    }
    assert (await _tool(api, "missing_ingredients", recipe="Quiche")).error

    # Only what is neither at home nor on the list is added, with its source.
    result = await _tool(
        api, "add_to_shopping_list", recipe="Lasagne", servings=2, items=["Brot"]
    )
    assert result.data == {
        "added": ["Brot", "125 g Lasagneplatten"],
        "recipe": "Lasagne",
        "already_on_list": ["250 g Hackfleisch"],
    }
    assert data.shopping.items[-1].sources == ["Lasagne"]
    result = await _tool(api, "get_shopping_list")
    assert result.data == {
        "count": 3,
        "items": ["Hackfleisch", "Brot", "125 g Lasagneplatten"],
    }
    result = await _tool(api, "add_to_shopping_list", recipe="Lasagne", servings=2)
    assert result.data["added"] == []

    assert (await _tool(api, "add_to_shopping_list")).error
    result = await _tool(api, "add_to_shopping_list", recipe="Quiche")
    assert result.error
    assert result.data["error"] == "Recipe not found"


async def test_cooking_voice_flow(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """'Next step' at the end says so; cancel does not mark the dish cooked."""
    await _recipe(hass, "Toast", ["2 Scheiben Brot"], steps=["Toasten.", "Essen."])
    data = init_integration.runtime_data
    api = await _api(hass)
    result = await _tool(api, "cooking", action="start", recipe="Toast")
    assert result.data["last_step"] is False
    result = await _tool(api, "cooking", action="previous")
    assert result.data["no_more_steps"] is True
    result = await _tool(api, "cooking", action="next")
    assert result.data["last_step"] is True
    assert "no_more_steps" not in result.data
    result = await _tool(api, "cooking", action="next")
    assert result.data["no_more_steps"] is True
    assert result.data["text"] == "Essen."

    result = await _tool(api, "cooking", action="cancel")
    assert result.data == {"finished": True, "cooked": False}
    assert data.recipes.recipes[0].last_cooked_at is None
    result = await _tool(api, "cooking", action="next")
    assert result.error
