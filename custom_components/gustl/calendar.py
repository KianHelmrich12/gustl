"""Meal plan as a calendar entity."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any, override

from homeassistant.components.calendar import (
    CalendarEntity,
    CalendarEntityFeature,
    CalendarEvent,
)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import DOMAIN, Slot
from .data import GustlConfigEntry
from .entity import GustlEntity
from .models import MealPlanEntry
from .storage import NotFoundError

PARALLEL_UPDATES = 0

UPCOMING_DAYS = 14


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GustlConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the meal plan calendar."""
    async_add_entities([GustlMealPlanCalendar(entry)])


class GustlMealPlanCalendar(GustlEntity, CalendarEntity):
    """The household meal plan. Every slot of a day is one event."""

    _attr_supported_features = (
        CalendarEntityFeature.CREATE_EVENT
        | CalendarEntityFeature.UPDATE_EVENT
        | CalendarEntityFeature.DELETE_EVENT
    )

    def __init__(self, entry: GustlConfigEntry) -> None:
        """Initialize."""
        super().__init__(entry, "meal_plan")

    @override
    async def async_added_to_hass(self) -> None:
        """Follow changes of the plan and recipes."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self._data.plan.async_add_listener(self.async_write_ha_state)
        )
        self.async_on_remove(
            self._data.recipes.async_add_listener(self.async_write_ha_state)
        )

    @property
    @override
    def event(self) -> CalendarEvent | None:
        """Return the current or next meal."""
        now = dt_util.now()
        today = now.date()
        for entry in self._data.plan.between(
            today, today + timedelta(days=UPCOMING_DAYS)
        ):
            event = self._to_event(entry)
            if event.end_datetime_local > now:
                return event
        return None

    @override
    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Return meals between two points in time."""
        events = (
            self._to_event(entry)
            for entry in self._data.plan.between(
                dt_util.as_local(start_date).date(), dt_util.as_local(end_date).date()
            )
        )
        return [
            e
            for e in events
            if e.end_datetime_local > start_date and e.start_datetime_local < end_date
        ]

    @override
    async def async_create_event(self, **kwargs: Any) -> None:
        """Plan a meal. A recipe with the same name is linked automatically."""
        day, slot = self._day_and_slot(kwargs["dtstart"])
        summary = str(kwargs.get("summary") or "").strip()
        recipe = self._data.recipes.find_by_name(summary)
        self._data.plan.async_save(
            MealPlanEntry(
                day=day,
                slot=slot,
                title=summary,
                recipe_id=recipe.id if recipe else None,
                note=kwargs.get("description") or None,
            )
        )

    @override
    async def async_update_event(
        self,
        uid: str,
        event: dict[str, Any],
        recurrence_id: str | None = None,
        recurrence_range: str | None = None,
    ) -> None:
        """Change a planned meal."""
        current = self._get(uid)
        day, slot = self._day_and_slot(event["dtstart"])
        summary = str(event.get("summary") or current.title).strip()
        if summary != current.title:
            recipe = self._data.recipes.find_by_name(summary)
            current.recipe_id = recipe.id if recipe else None
        current.title = summary
        current.day = day
        current.slot = slot
        current.note = event.get("description") or None
        self._data.plan.async_save(current)

    @override
    async def async_delete_event(
        self,
        uid: str,
        recurrence_id: str | None = None,
        recurrence_range: str | None = None,
    ) -> None:
        """Remove a meal from the plan."""
        try:
            self._data.plan.async_delete(uid)
        except NotFoundError as err:
            raise self._not_found(uid) from err

    def _get(self, uid: str) -> MealPlanEntry:
        try:
            return self._data.plan.get(uid)
        except NotFoundError as err:
            raise self._not_found(uid) from err

    @staticmethod
    def _not_found(uid: str) -> ServiceValidationError:
        return ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="meal_not_found",
            translation_placeholders={"uid": uid},
        )

    def _day_and_slot(self, start: date | datetime) -> tuple[date, str]:
        settings = self._data.settings
        if isinstance(start, datetime):
            local = dt_util.as_local(start)
            return local.date(), settings.slot_for_time(local.time()).value
        # All-day events go to dinner, or the last enabled slot.
        slot = Slot.DINNER if Slot.DINNER in settings.slots else settings.slots[-1]
        return start, slot.value

    def _to_event(self, entry: MealPlanEntry) -> CalendarEvent:
        settings = self._data.settings
        slot = (
            Slot(entry.slot) if entry.slot in Slot._value2member_map_ else Slot.DINNER
        )
        start = datetime.combine(
            entry.day, settings.slot_times[slot], tzinfo=dt_util.get_default_time_zone()
        )
        return CalendarEvent(
            start=start,
            end=start + timedelta(minutes=settings.meal_duration),
            summary=entry.title,
            description=self._describe(entry),
            uid=entry.uid,
        )

    def _describe(self, entry: MealPlanEntry) -> str | None:
        german = self._data.settings.language.startswith("de")
        lines: list[str] = []
        if entry.note:
            lines.append(entry.note)
        if entry.leftovers_from:
            lines.append("Reste" if german else "Leftovers")
        if entry.cook_double:
            lines.append(
                "Doppelte Menge kochen (Reste für später)"
                if german
                else "Cook a double batch (leftovers for later)"
            )
        servings = entry.servings or self._data.settings.household_size
        if entry.recipe_id:
            lines.append(f"{'Portionen' if german else 'Servings'}: {servings:g}")
        return "\n".join(lines) or None
