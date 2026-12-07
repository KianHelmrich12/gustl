"""Tests for the meal planner (pure logic)."""

from datetime import date, datetime, time, timedelta

from freezegun.api import FrozenDateTimeFactory
import pytest

from custom_components.gustl.const import Diet, Slot
from custom_components.gustl.models import MealPlanEntry, MealStatus, Recipe
from custom_components.gustl.planning import (
    UNKNOWN_MINUTES,
    PlannedMeal,
    SlotRequest,
    ai_instructions,
    async_busy_times,
    candidates,
    check_ai_plan,
    free_minutes,
    rule_based_plan,
    slot_requests,
    to_entries,
)
from custom_components.gustl.recipes.ingredients import parse_ingredient
from custom_components.gustl.settings import GustlSettings
from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util

MONDAY = date(2026, 12, 7)


def _recipe(name: str, minutes: int | None, *lines: str, **kwargs) -> Recipe:
    return Recipe(
        name=name,
        total_minutes=minutes,
        ingredients=[parse_ingredient(line) for line in lines or ("1 Zwiebel",)],
        **kwargs,
    )


def _settings(**kwargs) -> GustlSettings:
    return GustlSettings(**kwargs)


def _at(day: date, hour: int, minute: int = 0) -> datetime:
    return datetime.combine(
        day, time(hour, minute), tzinfo=dt_util.get_default_time_zone()
    )


@pytest.fixture(autouse=True)
async def _tz(hass: HomeAssistant) -> None:
    await hass.config.async_set_time_zone("Europe/Berlin")


def test_free_minutes() -> None:
    dinner = _at(MONDAY, 18, 30)
    assert free_minutes(dinner, [], 30) == 30
    # A meeting until 18:10 leaves 20 minutes.
    assert free_minutes(dinner, [(_at(MONDAY, 17), _at(MONDAY, 18, 10))], 30) == 20
    # Events long before or after the slot do not matter.
    assert free_minutes(dinner, [(_at(MONDAY, 9), _at(MONDAY, 12))], 30) == 30
    assert free_minutes(dinner, [(_at(MONDAY, 20), _at(MONDAY, 21))], 30) == 30
    # An event during the meal leaves no time.
    assert free_minutes(dinner, [(_at(MONDAY, 18), _at(MONDAY, 20))], 30) == 0


def test_slot_requests_budgets() -> None:
    settings = _settings(weekday_minutes=30, weekend_minutes=90)
    saturday = MONDAY + timedelta(days=5)
    requests = slot_requests(
        settings,
        [MONDAY, MONDAY + timedelta(days=1), saturday],
        [Slot.DINNER],
        {(MONDAY + timedelta(days=1), Slot.DINNER)},
        [],
    )
    assert requests == [
        SlotRequest(MONDAY, Slot.DINNER, 30),
        SlotRequest(saturday, Slot.DINNER, 90),
    ]


def test_candidates_filter_and_history() -> None:
    settings = _settings(
        diet=Diet.VEGETARIAN, exclusions=("Erdnuss",), dislikes=("Pilze",)
    )
    veggie = _recipe("Gemüsecurry", 30, "1 Zucchini")
    meat = _recipe("Gulasch", 90, "500 g Rindfleisch")
    peanut = _recipe("Satay", 20, "2 EL Erdnussbutter")
    mushroom = _recipe("Pilzrisotto", None, "300 g Pilze")
    empty = Recipe(name="Leer")
    cooked = _recipe(
        "Shakshuka",
        25,
        "4 Eier",
        last_cooked_at=dt_util.as_utc(_at(MONDAY - timedelta(days=20), 19)),
    )
    history = [
        MealPlanEntry(day=MONDAY - timedelta(days=3), slot="dinner", title="x",
                      recipe_id=veggie.id),
        MealPlanEntry(day=MONDAY - timedelta(days=1), slot="dinner", title="x",
                      recipe_id=veggie.id, status=MealStatus.SKIPPED),
        MealPlanEntry(day=MONDAY - timedelta(days=9), slot="dinner", title="x",
                      recipe_id=veggie.id),
    ]  # fmt: skip
    pool = candidates(
        settings, [veggie, meat, peanut, mushroom, empty, cooked], history
    )
    by_name = {c.recipe.name: c for c in pool}
    assert set(by_name) == {"Gemüsecurry", "Pilzrisotto", "Shakshuka"}
    assert by_name["Gemüsecurry"].last_used == MONDAY - timedelta(days=3)
    assert by_name["Shakshuka"].last_used == MONDAY - timedelta(days=20)
    assert by_name["Pilzrisotto"].disliked
    assert by_name["Pilzrisotto"].minutes == UNKNOWN_MINUTES
    assert not by_name["Pilzrisotto"].known_duration


def _pool(*recipes: Recipe, settings: GustlSettings | None = None):
    return candidates(settings or _settings(), list(recipes), [])


def test_rule_based_plan_variety_budget_and_leftovers() -> None:
    quick = _recipe("Quick", 20)
    slow = _recipe("Slow", 80)
    old = _recipe("Old", 25, last_cooked_at=dt_util.utcnow() - timedelta(days=60))
    pool = _pool(quick, slow, old)
    requests = [
        SlotRequest(MONDAY, Slot.DINNER, 30),
        SlotRequest(MONDAY + timedelta(days=1), Slot.DINNER, 30),
        # No time on Wednesday: leftovers of Tuesday.
        SlotRequest(MONDAY + timedelta(days=2), Slot.DINNER, 0),
        # No time and no fresh meal the day before: stays free.
        SlotRequest(MONDAY + timedelta(days=3), Slot.DINNER, 0),
        SlotRequest(MONDAY + timedelta(days=5), Slot.DINNER, 90),
        # Everything was eaten within the week: leftovers of Saturday.
        SlotRequest(MONDAY + timedelta(days=6), Slot.DINNER, 90),
    ]
    result = rule_based_plan(requests, pool, no_repeat_days=7, seed=1)
    titles = [
        (m.day.weekday(), m.title, m.leftovers_of is not None) for m in result.meals
    ]
    # Never cooked recipes first, then the one cooked longest ago.
    assert titles[:2] == [(0, "Quick", False), (1, "Old", False)]
    assert titles[2] == (2, "Old", True)
    assert titles[3:] == [(5, "Slow", False), (6, "Slow", True)]
    assert result.unfilled == [requests[3]]
    assert result.meals[2].leftovers_of == (MONDAY + timedelta(days=1), Slot.DINNER)


def test_rule_based_plan_is_stable_per_seed() -> None:
    pool = _pool(*(_recipe(f"R{i}", 20) for i in range(8)))
    requests = [
        SlotRequest(MONDAY + timedelta(days=d), Slot.DINNER, 30) for d in range(3)
    ]
    first = rule_based_plan(requests, pool, no_repeat_days=7, seed=5)
    again = rule_based_plan(requests, pool, no_repeat_days=7, seed=5)
    assert [m.title for m in first.meals] == [m.title for m in again.meals]
    assert len({m.title for m in first.meals}) == 3


def test_rule_based_plan_keeps_given_meals() -> None:
    a = _recipe("A", 20)
    pool = _pool(a, _recipe("B", 20))
    requests = [
        SlotRequest(MONDAY, Slot.DINNER, 30),
        SlotRequest(MONDAY, Slot.LUNCH, 30),
    ]
    given = [PlannedMeal(MONDAY, Slot.DINNER, a.id, "A", by_ai=True)]
    result = rule_based_plan(requests, pool, no_repeat_days=7, seed=1, meals=given)
    assert [(m.slot, m.title, m.by_ai) for m in result.meals] == [
        (Slot.LUNCH, "B", False),
        (Slot.DINNER, "A", True),
    ]


def test_check_ai_plan() -> None:
    a = _recipe("A", 20)
    b = _recipe("B", 60)
    c = _recipe("C", 20)
    pool = _pool(a, b, c)
    tue = MONDAY + timedelta(days=1)
    wed = MONDAY + timedelta(days=2)
    requests = [
        SlotRequest(MONDAY, Slot.DINNER, 30),
        SlotRequest(tue, Slot.DINNER, 30),
        SlotRequest(wed, Slot.DINNER, 30),
        SlotRequest(wed, Slot.LUNCH, 30),
    ]
    answer = {
        "meals": [
            {"date": "2026-12-07", "slot": "dinner", "recipe_id": a.id, "reason": "r"},
            "nonsense",
            # Unknown recipe, slot not requested, too long, repeated.
            {"date": "2026-12-08", "slot": "dinner", "recipe_id": "made-up"},
            {"date": "2026-12-20", "slot": "dinner", "recipe_id": c.id},
            {"date": "2026-12-08", "slot": "dinner", "recipe_id": b.id},
            {"date": "2026-12-08", "slot": "dinner", "recipe_id": a.id},
            # Valid leftovers; leftovers without a source.
            {"date": "2026-12-09", "slot": "dinner", "recipe_id": a.id, "leftovers": True},
            {"date": "2026-12-09", "slot": "lunch", "recipe_id": c.id, "leftovers": True},
            {"date": "2026-12-09", "slot": "lunch", "recipe_id": c.id},
        ]
    }  # fmt: skip
    meals, rejected = check_ai_plan(answer, requests, pool, no_repeat_days=7)
    assert rejected == 6
    assert [(m.day, m.slot, m.title, m.leftovers_of) for m in meals] == [
        (MONDAY, Slot.DINNER, "A", None),
        (wed, Slot.DINNER, "A", (MONDAY, Slot.DINNER)),
        (wed, Slot.LUNCH, "C", None),
    ]
    assert meals[0].reason == "r"
    assert all(m.by_ai for m in meals)
    assert check_ai_plan({"meals": "x"}, requests, pool, no_repeat_days=7) == ([], 0)


def test_to_entries_links_leftovers() -> None:
    tue = MONDAY + timedelta(days=1)
    old = MealPlanEntry(day=tue, slot="dinner", title="old")
    kept = MealPlanEntry(day=MONDAY, slot="lunch", title="kept", recipe_id="k")
    meals = [
        PlannedMeal(MONDAY, Slot.DINNER, "a", "A"),
        PlannedMeal(tue, Slot.DINNER, "a", "A", leftovers_of=(MONDAY, Slot.DINNER)),
        PlannedMeal(tue, Slot.LUNCH, "k", "kept", leftovers_of=(MONDAY, Slot.LUNCH)),
        PlannedMeal(
            tue, Slot.BREAKFAST, "x", "X", leftovers_of=(MONDAY, Slot.BREAKFAST)
        ),
    ]
    existing = {(tue, Slot.DINNER): old, (MONDAY, Slot.LUNCH): kept}
    entries = {(e.day, e.slot): e for e in to_entries(meals, existing)}
    source = entries[(MONDAY, "dinner")]
    assert source.cook_double
    assert entries[(tue, "dinner")].leftovers_from == source.uid
    assert entries[(tue, "dinner")].uid == old.uid
    assert entries[(MONDAY, "lunch")] is kept
    assert kept.cook_double
    assert entries[(tue, "breakfast")].leftovers_from is None


def test_ai_instructions() -> None:
    settings = _settings(household_size=3)
    a = _recipe("Curry", None, tags=["indisch"])
    pool = _pool(a, settings=settings)
    pool[0].disliked = True
    text = ai_instructions(
        settings, [SlotRequest(MONDAY, Slot.DINNER, 30)], pool, "Mehr Fisch", "German"
    )
    assert "2026-12-07 (Monday) dinner: 30 min available" in text
    assert f"id={a.id} | Curry | 45 min (estimated) | tags: indisch" in text
    assert "last eaten: never | contains disliked food" in text
    assert "Household size: 3" in text
    assert text.endswith("Wishes of the household: Mehr Fisch")


async def test_busy_times(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    assert await async_busy_times(hass, [], MONDAY, MONDAY) == []

    calls: list[ServiceCall] = []

    async def get_events(call: ServiceCall):
        calls.append(call)
        return {
            "calendar.work": {
                "events": [
                    {
                        "start": "2026-12-07T17:00:00+01:00",
                        "end": "2026-12-07T18:00:00+01:00",
                    },
                    {"start": "2026-12-07", "end": "2026-12-08"},
                    {"start": "2026-12-07Tbroken", "end": "2026-12-07Tbroken"},
                    "nonsense",
                ]
            },
            "calendar.other": "nonsense",
        }

    hass.services.async_register(
        "calendar", "get_events", get_events, supports_response=SupportsResponse.ONLY
    )
    busy = await async_busy_times(hass, ["calendar.work"], MONDAY, MONDAY)
    assert busy == [(_at(MONDAY, 17), _at(MONDAY, 18))]
    assert calls[0].data["end_date_time"] == _at(MONDAY + timedelta(days=1), 0)

    async def failing(call: ServiceCall):
        raise HomeAssistantError("boom")

    hass.services.async_register(
        "calendar", "get_events", failing, supports_response=SupportsResponse.ONLY
    )
    assert await async_busy_times(hass, ["calendar.work"], MONDAY, MONDAY) == []
