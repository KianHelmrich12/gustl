"""Typed view of the config entry options."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import time
from typing import Any

from homeassistant.util import dt as dt_util

from .const import (
    DEFAULT_EXPIRY_DAYS,
    DEFAULT_HOUSEHOLD_SIZE,
    DEFAULT_MEAL_DURATION,
    DEFAULT_NO_REPEAT_DAYS,
    DEFAULT_SLOT_TIMES,
    DEFAULT_SLOTS,
    DEFAULT_WEEKDAY_MINUTES,
    DEFAULT_WEEKEND_MINUTES,
    SLOT_TIME_KEYS,
    ConfKey,
    Diet,
    Slot,
)


@dataclass(slots=True, frozen=True, kw_only=True)
class GustlSettings:
    """Household settings of Gustl."""

    household_size: int = DEFAULT_HOUSEHOLD_SIZE
    language: str = "de"
    diet: Diet = Diet.OMNIVORE
    exclusions: tuple[str, ...] = ()
    dislikes: tuple[str, ...] = ()
    slots: tuple[Slot, ...] = tuple(Slot(s) for s in DEFAULT_SLOTS)
    slot_times: dict[Slot, time] = field(
        default_factory=lambda: dict(DEFAULT_SLOT_TIMES)
    )
    meal_duration: int = DEFAULT_MEAL_DURATION
    no_repeat_days: int = DEFAULT_NO_REPEAT_DAYS
    weekday_minutes: int = DEFAULT_WEEKDAY_MINUTES
    weekend_minutes: int = DEFAULT_WEEKEND_MINUTES
    busy_calendars: tuple[str, ...] = ()
    step_script: str | None = None
    shopping_to_pantry: bool = True
    consume_pantry: bool = False
    expiry_days: int = DEFAULT_EXPIRY_DAYS
    ai_task_entity: str | None = None
    llm_tools: bool = True

    @classmethod
    def from_options(
        cls, options: dict[str, Any], *, default_language: str
    ) -> GustlSettings:
        """Create from config entry options."""
        slot_times = dict(DEFAULT_SLOT_TIMES)
        for slot, key in SLOT_TIME_KEYS.items():
            if (value := options.get(key)) and (parsed := dt_util.parse_time(value)):
                slot_times[slot] = parsed
        slots = tuple(
            Slot(s) for s in Slot if s in options.get(ConfKey.SLOTS, DEFAULT_SLOTS)
        )
        return cls(
            household_size=int(
                options.get(ConfKey.HOUSEHOLD_SIZE, DEFAULT_HOUSEHOLD_SIZE)
            ),
            language=options.get(ConfKey.LANGUAGE, default_language),
            diet=Diet(options.get(ConfKey.DIET, Diet.OMNIVORE)),
            exclusions=tuple(options.get(ConfKey.EXCLUSIONS, ())),
            dislikes=tuple(options.get(ConfKey.DISLIKES, ())),
            slots=slots or (Slot.DINNER,),
            slot_times=slot_times,
            meal_duration=int(
                options.get(ConfKey.MEAL_DURATION, DEFAULT_MEAL_DURATION)
            ),
            no_repeat_days=int(
                options.get(ConfKey.NO_REPEAT_DAYS, DEFAULT_NO_REPEAT_DAYS)
            ),
            weekday_minutes=int(
                options.get(ConfKey.WEEKDAY_MINUTES, DEFAULT_WEEKDAY_MINUTES)
            ),
            weekend_minutes=int(
                options.get(ConfKey.WEEKEND_MINUTES, DEFAULT_WEEKEND_MINUTES)
            ),
            busy_calendars=tuple(options.get(ConfKey.BUSY_CALENDARS, ())),
            step_script=options.get(ConfKey.STEP_SCRIPT) or None,
            shopping_to_pantry=bool(options.get(ConfKey.SHOPPING_TO_PANTRY, True)),
            consume_pantry=bool(options.get(ConfKey.CONSUME_PANTRY, False)),
            expiry_days=int(options.get(ConfKey.EXPIRY_DAYS, DEFAULT_EXPIRY_DAYS)),
            ai_task_entity=options.get(ConfKey.AI_TASK_ENTITY) or None,
            llm_tools=bool(options.get(ConfKey.LLM_TOOLS, True)),
        )

    def slot_for_time(self, value: time) -> Slot:
        """Return the enabled slot whose time is closest to ``value``."""
        minutes = value.hour * 60 + value.minute

        def distance(slot: Slot) -> int:
            t = self.slot_times[slot]
            return abs(t.hour * 60 + t.minute - minutes)

        return min(self.slots, key=distance)
