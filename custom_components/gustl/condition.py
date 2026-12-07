"""Conditions of Gustl: cooking mode and the meal plan."""

from __future__ import annotations

from datetime import timedelta
from typing import Any, Unpack, cast, override

import probatio

from homeassistant.const import CONF_OPTIONS
from homeassistant.core import HomeAssistant
from homeassistant.helpers.condition import (
    Condition,
    ConditionCheckParams,
    ConditionConfig,
)
from homeassistant.helpers.typing import ConfigType
from homeassistant.util import dt as dt_util

from .models import MealStatus
from .trigger import ANY, CONF_SLOT, SLOT_CHOICES, gustl_data

CONF_DAY = "day"
DAY_CHOICES = ["today", "tomorrow"]


class _OptionCondition(Condition):
    """A condition configured by options only."""

    _schema = probatio.Schema({probatio.Required(CONF_OPTIONS, default=dict): {}})

    @classmethod
    @override
    async def async_validate_config(
        cls, hass: HomeAssistant, config: ConfigType
    ) -> ConfigType:
        """Validate config."""
        return cast(ConfigType, cls._schema(config))

    def __init__(self, hass: HomeAssistant, config: ConditionConfig) -> None:
        """Initialize the condition."""
        super().__init__(hass, config)
        self._options: dict[str, Any] = config.options or {}


class IsCookingCondition(_OptionCondition):
    """Test if cooking mode is active."""

    @override
    def _async_check(self, **kwargs: Unpack[ConditionCheckParams]) -> bool:
        """Check the condition."""
        data = gustl_data(self._hass)
        return data is not None and data.cooking.session is not None


class MealPlannedCondition(_OptionCondition):
    """Test if a meal is planned today or tomorrow (in a slot)."""

    _schema = probatio.Schema(
        {
            probatio.Required(CONF_OPTIONS, default=dict): {
                probatio.Optional(CONF_DAY, default="today"): probatio.In(DAY_CHOICES),
                probatio.Optional(CONF_SLOT, default=ANY): probatio.In(SLOT_CHOICES),
            }
        }
    )

    @override
    def _async_check(self, **kwargs: Unpack[ConditionCheckParams]) -> bool:
        """Check the condition."""
        if (data := gustl_data(self._hass)) is None:
            return False
        day = dt_util.now().date()
        if self._options[CONF_DAY] == "tomorrow":
            day += timedelta(days=1)
        slot = self._options[CONF_SLOT]
        return any(
            meal.status == MealStatus.PLANNED and slot in (ANY, meal.slot)
            for meal in data.plan.between(day, day)
        )


CONDITIONS: dict[str, type[Condition]] = {
    "is_cooking": IsCookingCondition,
    "meal_planned": MealPlannedCondition,
}


async def async_get_conditions(hass: HomeAssistant) -> dict[str, type[Condition]]:
    """Return the conditions of Gustl."""
    return CONDITIONS
