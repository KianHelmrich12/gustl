"""Tests for the AI-backed actions: generate_plan and AI recipe import."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant.common import MockConfigEntry, async_capture_events
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.gustl.const import DOMAIN, EVENT_PLAN_UPDATED, ConfKey
from homeassistant.components.ai_task import GenDataTaskResult
from homeassistant.components.ai_task.const import DATA_PREFERENCES
from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError

GENERATE = "custom_components.gustl.ai.ai_task.async_generate_data"
AI_RECIPE = {
    "is_recipe": True,
    "name": "Linsen-Dal",
    "ingredients": ["250 g rote Linsen"],
    "steps": ["Kochen."],
}


@pytest.fixture(autouse=True)
def _freeze(freezer: FrozenDateTimeFactory) -> None:
    freezer.move_to("2026-12-07T10:00:00+01:00")


def _enable_ai(hass: HomeAssistant) -> None:
    hass.config.components.add("ai_task")
    hass.data[DATA_PREFERENCES] = SimpleNamespace(gen_data_entity_id="ai_task.x")


async def _call(hass: HomeAssistant, service: str, data: dict | None = None):
    return await hass.services.async_call(
        DOMAIN, service, data or {}, blocking=True, return_response=True
    )


async def _recipes(hass: HomeAssistant) -> dict[str, str]:
    ids = {}
    for name, minutes, ingredients in (
        ("Gemüsecurry", 30, ["1 Zucchini"]),
        ("Ofengemüse", 60, ["1 kg Kartoffeln"]),
        ("Pasta", 20, ["200 g Nudeln"]),
        ("Gulasch", 20, ["500 g Rindfleisch"]),  # not vegetarian
        ("Satay", 20, ["2 EL Erdnüsse"]),  # excluded
    ):
        result = await _call(
            hass,
            "create_recipe",
            {"name": name, "ingredients": ingredients, "total_minutes": minutes},
        )
        ids[name] = result["recipe"]["id"]
    return ids


async def test_generate_plan_rule_based(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    await _recipes(hass)
    events = async_capture_events(hass, EVENT_PLAN_UPDATED)
    await _call(
        hass, "set_meal", {"date": "2026-12-07", "slot": "dinner", "title": "Pizza"}
    )

    preview = await _call(
        hass, "generate_plan", {"days": 2, "slots": ["dinner"], "dry_run": True}
    )
    assert preview["saved"] is False
    assert preview["used_ai"] is False
    assert [(m["date"], m["title"]) for m in preview["meals"]] == [
        ("2026-12-08", preview["meals"][0]["title"])
    ]
    assert preview["meals"][0]["title"] in {"Gemüsecurry", "Pasta"}
    assert len(events) == 1

    result = await _call(hass, "generate_plan", {"days": 2, "slots": ["dinner"]})
    assert result["meals"] == preview["meals"]
    plan = await _call(hass, "get_meal_plan", {"end_date": "2026-12-08"})
    assert [m["title"] for m in plan["meals"]] == ["Pizza", result["meals"][0]["title"]]
    assert events[-1].data == {"start_date": "2026-12-07", "end_date": "2026-12-08"}

    # Overwrite replans the Pizza; lunch and dinner from the options.
    result = await _call(hass, "generate_plan", {"days": 1, "overwrite": True})
    titles = {m["title"] for m in result["meals"]}
    assert "Pizza" not in titles
    assert titles <= {"Gemüsecurry", "Pasta"}


async def test_generate_plan_with_ai(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    ids = await _recipes(hass)
    _enable_ai(hass)
    answer = {
        "meals": [
            {"date": "2026-12-07", "slot": "dinner", "recipe_id": ids["Pasta"],
             "reason": "Schnell"},
            {"date": "2026-12-08", "slot": "dinner", "recipe_id": ids["Gulasch"]},
        ]
    }  # fmt: skip
    mock = AsyncMock(return_value=GenDataTaskResult("c", answer))
    with patch(GENERATE, mock):
        result = await _call(
            hass,
            "generate_plan",
            {"days": 2, "slots": ["dinner"], "wishes": "Nudeln"},
        )
    assert result["used_ai"] is True
    instructions = mock.call_args.kwargs["instructions"]
    assert "Wishes of the household: Nudeln" in instructions
    assert ids["Gulasch"] not in instructions
    assert ids["Satay"] not in instructions
    first, second = result["meals"]
    assert (first["title"], first["reason"], first["by_ai"]) == (
        "Pasta",
        "Schnell",
        True,
    )
    # The non-vegetarian pick was rejected and filled without AI.
    assert second["by_ai"] is False
    assert second["title"] == "Gemüsecurry"
    plan = await _call(hass, "get_meal_plan")
    assert plan["meals"][0]["note"] == "Schnell"


async def test_generate_plan_ai_failure(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    await _recipes(hass)
    _enable_ai(hass)
    with patch(GENERATE, AsyncMock(side_effect=HomeAssistantError("down"))):
        # Automatic mode falls back to the rule-based plan.
        result = await _call(hass, "generate_plan", {"days": 1, "dry_run": True})
        assert result["used_ai"] is False
        assert len(result["meals"]) == 2
        # Asking for AI explicitly reports the error.
        with pytest.raises(HomeAssistantError) as err:
            await _call(hass, "generate_plan", {"days": 1, "use_ai": True})
        assert err.value.translation_key == "ai_failed"
    # use_ai=False never calls the AI.
    with patch(GENERATE, AsyncMock()) as mock:
        await _call(hass, "generate_plan", {"days": 1, "use_ai": False})
    mock.assert_not_called()


async def test_generate_plan_busy_calendar(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    await _recipes(hass)

    calls: list[ServiceCall] = []

    async def get_events(call: ServiceCall):
        calls.append(call)
        return {
            "calendar.work": {
                "events": [
                    {
                        "start": "2026-12-07T17:00:00+01:00",
                        "end": "2026-12-07T19:30:00+01:00",
                    }
                ]
            }
        }

    hass.services.async_register(
        "calendar", "get_events", get_events, supports_response=SupportsResponse.ONLY
    )
    hass.config_entries.async_update_entry(
        init_integration,
        options={
            **init_integration.options,
            ConfKey.BUSY_CALENDARS: ["calendar.work", "calendar.gustl_essensplan"],
        },
    )
    await hass.config_entries.async_reload(init_integration.entry_id)
    await hass.async_block_till_done()
    result = await _call(
        hass, "generate_plan", {"days": 1, "slots": ["dinner"], "dry_run": True}
    )
    assert result["meals"] == []
    assert result["unfilled"] == [
        {"date": "2026-12-07", "slot": "dinner", "minutes": 0}
    ]
    # Gustl's own meal plan calendar is never read as busy time.
    assert calls[0].data["entity_id"] == ["calendar.work"]


async def test_import_recipe_with_ai(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "import_recipe")
    assert err.value.translation_key == "import_needs_source"

    # Without AI, only a text with sections can be read.
    with pytest.raises(HomeAssistantError) as err:
        await _call(hass, "import_recipe", {"text": "Dal"})
    assert err.value.translation_key == "text_needs_ai"
    result = await _call(
        hass,
        "import_recipe",
        {"text": "Dal\nZutaten:\n250 g rote Linsen\nZubereitung:\nKochen."},
    )
    assert result["recipe"]["name"] == "Dal"
    assert result["recipe"]["source"]["origin"] == "text"

    _enable_ai(hass)
    mock = AsyncMock(return_value=GenDataTaskResult("c", AI_RECIPE))
    page = "<html><body><nav>x</nav><h1>Dal</h1><p>250 g Linsen</p></body></html>"
    aioclient_mock.get("https://plain.example/dal", text=page)
    with patch(GENERATE, mock):
        result = await _call(hass, "import_recipe", {"text": "Dal mit Linsen"})
        assert result["recipe"]["source"]["origin"] == "text"

        result = await _call(
            hass,
            "import_recipe",
            {
                "image": {
                    "media_content_id": "media-source://media_source/local/dal.jpg",
                    "media_content_type": "image/jpeg",
                }
            },
        )
        assert result["recipe"]["source"]["origin"] == "photo"
        assert mock.call_args.kwargs["attachments"] == [
            {
                "media_content_id": "media-source://media_source/local/dal.jpg",
                "media_content_type": "image/jpeg",
            }
        ]

        # A page without JSON-LD is read by the AI.
        result = await _call(
            hass, "import_recipe", {"url": "https://plain.example/dal"}
        )
        assert result["recipe"]["source"] == {
            "origin": "url",
            "url": "https://plain.example/dal",
            "name": None,
        }
        assert mock.call_args.kwargs["instructions"].endswith("Dal\n250 g Linsen")
    assert len(init_integration.runtime_data.recipes.recipes) == 4
