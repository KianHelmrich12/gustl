"""Constants for Gustl."""

from __future__ import annotations

from datetime import time
from enum import StrEnum
import logging
from typing import Final

DOMAIN: Final = "gustl"
LOGGER = logging.getLogger(__package__)

STORAGE_VERSION: Final = 1
STORAGE_KEY_RECIPES: Final = f"{DOMAIN}.recipes"
STORAGE_KEY_PLAN: Final = f"{DOMAIN}.plan"
STORAGE_KEY_SHOPPING: Final = f"{DOMAIN}.shopping"
STORAGE_KEY_PANTRY: Final = f"{DOMAIN}.pantry"
SAVE_DELAY: Final = 2


class ConfKey(StrEnum):
    """Keys of the config entry options."""

    HOUSEHOLD_SIZE = "household_size"
    LANGUAGE = "language"
    DIET = "diet"
    EXCLUSIONS = "exclusions"
    DISLIKES = "dislikes"
    SLOTS = "slots"
    BREAKFAST_TIME = "breakfast_time"
    LUNCH_TIME = "lunch_time"
    DINNER_TIME = "dinner_time"
    MEAL_DURATION = "meal_duration"
    NO_REPEAT_DAYS = "no_repeat_days"
    WEEKDAY_MINUTES = "weekday_minutes"
    WEEKEND_MINUTES = "weekend_minutes"
    BUSY_CALENDARS = "busy_calendars"
    STEP_SCRIPT = "step_script"
    SHOPPING_TO_PANTRY = "shopping_to_pantry"
    CONSUME_PANTRY = "consume_pantry"
    EXPIRY_DAYS = "expiry_days"
    AI_TASK_ENTITY = "ai_task_entity"
    LLM_TOOLS = "llm_tools"


class Diet(StrEnum):
    """Diets the household follows."""

    OMNIVORE = "omnivore"
    FLEXITARIAN = "flexitarian"
    PESCETARIAN = "pescetarian"
    VEGETARIAN = "vegetarian"
    VEGAN = "vegan"


class Slot(StrEnum):
    """Meal slots of a day."""

    BREAKFAST = "breakfast"
    LUNCH = "lunch"
    DINNER = "dinner"


SLOT_TIME_KEYS: Final = {
    Slot.BREAKFAST: ConfKey.BREAKFAST_TIME,
    Slot.LUNCH: ConfKey.LUNCH_TIME,
    Slot.DINNER: ConfKey.DINNER_TIME,
}

DEFAULT_SLOT_TIMES: Final = {
    Slot.BREAKFAST: time(7, 30),
    Slot.LUNCH: time(12, 30),
    Slot.DINNER: time(18, 30),
}

DEFAULT_HOUSEHOLD_SIZE: Final = 2
DEFAULT_SLOTS: Final = [Slot.DINNER.value]
DEFAULT_MEAL_DURATION: Final = 45
DEFAULT_NO_REPEAT_DAYS: Final = 7
DEFAULT_WEEKDAY_MINUTES: Final = 30
DEFAULT_WEEKEND_MINUTES: Final = 90
DEFAULT_EXPIRY_DAYS: Final = 3

SUPPORTED_LANGUAGES: Final = ["de", "en"]

EVENT_PLAN_UPDATED: Final = f"{DOMAIN}_plan_updated"
EVENT_SHOPPING_LIST_GENERATED: Final = f"{DOMAIN}_shopping_list_generated"
EVENT_COOKING_STARTED: Final = f"{DOMAIN}_cooking_started"
EVENT_COOKING_STEP: Final = f"{DOMAIN}_cooking_step"
EVENT_COOKING_FINISHED: Final = f"{DOMAIN}_cooking_finished"

PANEL_URL: Final = DOMAIN
FRONTEND_URL: Final = f"/{DOMAIN}_frontend"

USER_AGENT: Final = "Mozilla/5.0 (compatible; HomeAssistant-Gustl/1.0; +recipe-import)"
MAX_PAGE_BYTES: Final = 5 * 1024 * 1024
FETCH_TIMEOUT: Final = 20
