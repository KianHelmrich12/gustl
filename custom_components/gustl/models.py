"""Data model of Gustl.

The dataclasses here are plain data: they know how to turn themselves into
JSON-compatible dicts and back, and nothing about Home Assistant.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from enum import StrEnum
from typing import Any, Self

from homeassistant.util import dt as dt_util, ulid as ulid_util


def new_id() -> str:
    """Return a new sortable unique id."""
    return ulid_util.ulid_now()


class ImportOrigin(StrEnum):
    """Where a recipe came from."""

    MANUAL = "manual"
    URL = "url"
    TEXT = "text"
    PHOTO = "photo"
    MEALIE = "mealie"
    TANDOOR = "tandoor"
    AI = "ai"


class MealStatus(StrEnum):
    """Status of a planned meal."""

    PLANNED = "planned"
    COOKED = "cooked"
    SKIPPED = "skipped"


class ShoppingStatus(StrEnum):
    """Status of a shopping list item."""

    NEEDS_ACTION = "needs_action"
    COMPLETED = "completed"


@dataclass(slots=True, kw_only=True)
class IngredientLine:
    """One ingredient line of a recipe, e.g. ``200 g Mehl, gesiebt``."""

    id: str = field(default_factory=new_id)
    raw: str = ""
    quantity: float | None = None
    quantity_max: float | None = None
    unit: str | None = None
    food: str = ""
    food_key: str = ""
    note: str | None = None
    group: str | None = None
    optional: bool = False

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible dict."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        """Create from a dict produced by ``to_dict``."""
        return cls(
            id=data.get("id") or new_id(),
            raw=data.get("raw", ""),
            quantity=_opt_float(data.get("quantity")),
            quantity_max=_opt_float(data.get("quantity_max")),
            unit=data.get("unit"),
            food=data.get("food", ""),
            food_key=data.get("food_key", ""),
            note=data.get("note"),
            group=data.get("group"),
            optional=bool(data.get("optional", False)),
        )


@dataclass(slots=True, kw_only=True)
class Step:
    """One preparation step."""

    id: str = field(default_factory=new_id)
    text: str
    duration_s: int | None = None
    temperature_c: int | None = None
    timer_label: str | None = None
    group: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible dict."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        """Create from a dict produced by ``to_dict``."""
        return cls(
            id=data.get("id") or new_id(),
            text=data["text"],
            duration_s=_opt_int(data.get("duration_s")),
            temperature_c=_opt_int(data.get("temperature_c")),
            timer_label=data.get("timer_label"),
            group=data.get("group"),
        )


@dataclass(slots=True, kw_only=True)
class Source:
    """Where a recipe was taken from."""

    origin: ImportOrigin = ImportOrigin.MANUAL
    url: str | None = None
    name: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible dict."""
        return {"origin": self.origin.value, "url": self.url, "name": self.name}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        """Create from a dict produced by ``to_dict``."""
        return cls(
            origin=ImportOrigin(data.get("origin", ImportOrigin.MANUAL)),
            url=data.get("url"),
            name=data.get("name"),
        )


@dataclass(slots=True, kw_only=True)
class Recipe:
    """A recipe."""

    id: str = field(default_factory=new_id)
    name: str
    description: str | None = None
    servings: float = 4
    yield_text: str | None = None
    prep_minutes: int | None = None
    cook_minutes: int | None = None
    total_minutes: int | None = None
    ingredients: list[IngredientLine] = field(default_factory=list)
    steps: list[Step] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    cuisine: str | None = None
    course: str | None = None
    images: list[str] = field(default_factory=list)
    image_url: str | None = None
    source: Source = field(default_factory=Source)
    rating: int | None = None
    notes: str | None = None
    nutrition: dict[str, str] | None = None
    created_at: datetime = field(default_factory=dt_util.utcnow)
    updated_at: datetime = field(default_factory=dt_util.utcnow)
    last_cooked_at: datetime | None = None

    @property
    def duration_minutes(self) -> int | None:
        """Return the best known total duration."""
        if self.total_minutes:
            return self.total_minutes
        parts = [p for p in (self.prep_minutes, self.cook_minutes) if p]
        return sum(parts) if parts else None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible dict."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "servings": self.servings,
            "yield_text": self.yield_text,
            "prep_minutes": self.prep_minutes,
            "cook_minutes": self.cook_minutes,
            "total_minutes": self.total_minutes,
            "ingredients": [i.to_dict() for i in self.ingredients],
            "steps": [s.to_dict() for s in self.steps],
            "tags": list(self.tags),
            "cuisine": self.cuisine,
            "course": self.course,
            "images": list(self.images),
            "image_url": self.image_url,
            "source": self.source.to_dict(),
            "rating": self.rating,
            "notes": self.notes,
            "nutrition": self.nutrition,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "last_cooked_at": (
                self.last_cooked_at.isoformat() if self.last_cooked_at else None
            ),
        }

    def to_summary(self) -> dict[str, Any]:
        """Return a short dict for lists and search results."""
        return {
            "id": self.id,
            "name": self.name,
            "servings": self.servings,
            "total_minutes": self.duration_minutes,
            "tags": list(self.tags),
            "image_url": self.image_url,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        """Create from a dict produced by ``to_dict``."""
        now = dt_util.utcnow()
        return cls(
            id=data.get("id") or new_id(),
            name=data["name"],
            description=data.get("description"),
            servings=float(data.get("servings") or 4),
            yield_text=data.get("yield_text"),
            prep_minutes=_opt_int(data.get("prep_minutes")),
            cook_minutes=_opt_int(data.get("cook_minutes")),
            total_minutes=_opt_int(data.get("total_minutes")),
            ingredients=[
                IngredientLine.from_dict(i) for i in data.get("ingredients", [])
            ],
            steps=[Step.from_dict(s) for s in data.get("steps", [])],
            tags=list(data.get("tags", [])),
            cuisine=data.get("cuisine"),
            course=data.get("course"),
            images=list(data.get("images", [])),
            image_url=data.get("image_url"),
            source=Source.from_dict(data.get("source") or {}),
            rating=_opt_int(data.get("rating")),
            notes=data.get("notes"),
            nutrition=data.get("nutrition"),
            created_at=_parse_dt(data.get("created_at")) or now,
            updated_at=_parse_dt(data.get("updated_at")) or now,
            last_cooked_at=_parse_dt(data.get("last_cooked_at")),
        )


@dataclass(slots=True, kw_only=True)
class MealPlanEntry:
    """A meal in the plan: one slot on one day."""

    uid: str = field(default_factory=new_id)
    day: date
    slot: str
    title: str
    recipe_id: str | None = None
    servings: float | None = None
    leftovers_from: str | None = None
    cook_double: bool = False
    note: str | None = None
    status: MealStatus = MealStatus.PLANNED

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible dict."""
        return {
            "uid": self.uid,
            "day": self.day.isoformat(),
            "slot": self.slot,
            "title": self.title,
            "recipe_id": self.recipe_id,
            "servings": self.servings,
            "leftovers_from": self.leftovers_from,
            "cook_double": self.cook_double,
            "note": self.note,
            "status": self.status.value,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        """Create from a dict produced by ``to_dict``."""
        return cls(
            uid=data.get("uid") or new_id(),
            day=date.fromisoformat(data["day"]),
            slot=data["slot"],
            title=data["title"],
            recipe_id=data.get("recipe_id"),
            servings=_opt_float(data.get("servings")),
            leftovers_from=data.get("leftovers_from"),
            cook_double=bool(data.get("cook_double", False)),
            note=data.get("note"),
            status=MealStatus(data.get("status", MealStatus.PLANNED)),
        )


@dataclass(slots=True, kw_only=True)
class ShoppingItem:
    """An item on the shopping list."""

    uid: str = field(default_factory=new_id)
    summary: str
    food_key: str = ""
    quantity: float | None = None
    unit: str | None = None
    aisle: str = "other"
    description: str | None = None
    status: ShoppingStatus = ShoppingStatus.NEEDS_ACTION
    generated: bool = False
    sources: list[str] = field(default_factory=list)
    # Best-before date; only used for pantry items.
    due: date | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible dict."""
        data = asdict(self)
        data["status"] = self.status.value
        data["due"] = self.due.isoformat() if self.due else None
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        """Create from a dict produced by ``to_dict``."""
        return cls(
            uid=data.get("uid") or new_id(),
            summary=data["summary"],
            food_key=data.get("food_key", ""),
            quantity=_opt_float(data.get("quantity")),
            unit=data.get("unit"),
            aisle=data.get("aisle", "other"),
            description=data.get("description"),
            status=ShoppingStatus(data.get("status", ShoppingStatus.NEEDS_ACTION)),
            generated=bool(data.get("generated", False)),
            sources=list(data.get("sources", [])),
            due=date.fromisoformat(data["due"]) if data.get("due") else None,
        )


def _opt_float(value: Any) -> float | None:
    return None if value is None else float(value)


def _opt_int(value: Any) -> int | None:
    return None if value is None else int(value)


def _parse_dt(value: Any) -> datetime | None:
    if not value:
        return None
    return dt_util.parse_datetime(value)
