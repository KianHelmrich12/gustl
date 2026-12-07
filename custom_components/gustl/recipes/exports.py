"""Read recipe exports of other recipe managers (Mealie, Tandoor) and schema.org JSON.

The importer is deliberately tolerant: it looks into ZIP files (also nested ones,
as Tandoor exports a ZIP of per-recipe ZIPs) for JSON files and recognises the
format by its fields, so it does not depend on folder layouts or file names.
"""

from __future__ import annotations

from collections.abc import Iterator
import io
import json
from pathlib import Path
from typing import Any
import zipfile

from ..models import ImportOrigin, IngredientLine, Recipe, Source, Step
from .ingredients import parse_ingredient
from .jsonld import _is_recipe, _walk, make_step, recipe_from_node
from .text import clean_text, parse_duration_minutes

MAX_FILE_BYTES = 50 * 1024 * 1024
MAX_JSON_BYTES = 5 * 1024 * 1024
MAX_DEPTH = 3


class ExportError(Exception):
    """The file is not a readable recipe export."""


def _number(value: Any) -> float | None:
    """Return a number from a number or a string with comma or dot."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int | float):
        return float(value)
    try:
        return float(str(value).strip().replace(",", "."))
    except ValueError:
        return None


def _format_amount(value: float) -> str:
    return f"{value:g}"


def _name(value: Any) -> str:
    if isinstance(value, dict):
        return clean_text(value.get("name") or "")
    return clean_text(value or "")


def _line(
    amount: float | None, unit: str, food: str, note: str, group: str | None
) -> IngredientLine | None:
    parts = [_format_amount(amount)] if amount else []
    parts += [p for p in (unit, food) if p]
    text = " ".join(parts)
    if note:
        text = f"{text}, {note}" if text else note
    text = clean_text(text)
    return parse_ingredient(text, group=group) if text else None


def _minutes(value: Any) -> int | None:
    number = _number(value)
    return round(number) if number else None


# ----- Mealie --------------------------------------------------------------


def _is_mealie(node: dict[str, Any]) -> bool:
    return "recipeIngredient" in node or "recipeInstructions" in node


def _mealie_ingredients(items: Any) -> list[IngredientLine]:
    lines: list[IngredientLine] = []
    group: str | None = None
    for item in items if isinstance(items, list) else []:
        if isinstance(item, str):
            if line := _line(None, "", item, "", group):
                lines.append(line)
            continue
        if not isinstance(item, dict):
            continue
        if title := clean_text(item.get("title") or ""):
            group = title
        food = _name(item.get("food"))
        if food:
            line = _line(
                _number(item.get("quantity")),
                _name(item.get("unit")),
                food,
                clean_text(item.get("note") or ""),
                group,
            )
        else:
            # Unparsed ingredients keep their text in note/display/originalText.
            text = clean_text(
                item.get("originalText")
                or item.get("display")
                or item.get("note")
                or ""
            )
            line = parse_ingredient(text, group=group) if text else None
        if line:
            lines.append(line)
    return lines


def _mealie_steps(items: Any) -> list[Step]:
    steps: list[Step] = []
    group: str | None = None
    for item in items if isinstance(items, list) else []:
        if isinstance(item, str):
            text, title = clean_text(item), ""
        elif isinstance(item, dict):
            text, title = (
                clean_text(item.get("text") or ""),
                clean_text(item.get("title") or ""),
            )
        else:
            continue
        group = title or group
        if text:
            steps.append(make_step(text, group))
    return steps


def _mealie_time(node: dict[str, Any], *keys: str) -> int | None:
    """Return minutes of the first known time; Mealie keeps them as free text."""
    for key in keys:
        if seconds := _number(node.get(f"{key}Seconds")):
            return round(seconds / 60) or None
        if minutes := parse_duration_minutes(node.get(key)):
            return minutes
    return None


def recipe_from_mealie(node: dict[str, Any]) -> Recipe:
    """Map a Mealie recipe to a Recipe."""
    name = clean_text(node.get("name") or "")
    if not name:
        raise ExportError("Recipe without a name")
    servings = _number(node.get("recipeServings")) or _number(
        node.get("recipeYieldQuantity")
    )
    tags = [
        _name(t) for t in (node.get("tags") or []) + (node.get("recipeCategory") or [])
    ]
    notes = [
        clean_text(n.get("text") or "")
        for n in node.get("notes") or []
        if isinstance(n, dict)
    ]
    return Recipe(
        name=name,
        description=clean_text(node.get("description") or "") or None,
        servings=servings or 4,
        yield_text=clean_text(node.get("recipeYield") or "") or None,
        prep_minutes=_mealie_time(node, "prepTime"),
        cook_minutes=_mealie_time(node, "performTime", "cookTime"),
        total_minutes=_mealie_time(node, "totalTime"),
        ingredients=_mealie_ingredients(node.get("recipeIngredient")),
        steps=_mealie_steps(node.get("recipeInstructions")),
        tags=list(dict.fromkeys(t for t in tags if t)),
        notes="\n".join(n for n in notes if n) or None,
        source=Source(
            origin=ImportOrigin.MEALIE,
            url=node.get("orgURL") or None,
            name="Mealie",
        ),
    )


# ----- Tandoor -------------------------------------------------------------


def _is_tandoor(node: dict[str, Any]) -> bool:
    steps = node.get("steps")
    return (
        isinstance(steps, list)
        and bool(steps)
        and all(isinstance(s, dict) and "instruction" in s for s in steps)
    )


def recipe_from_tandoor(node: dict[str, Any]) -> Recipe:
    """Map a Tandoor recipe (``recipe.json`` of its default export) to a Recipe."""
    name = clean_text(node.get("name") or "")
    if not name:
        raise ExportError("Recipe without a name")
    ingredients: list[IngredientLine] = []
    steps: list[Step] = []
    for step in sorted(node["steps"], key=lambda s: _number(s.get("order")) or 0):
        step_name = clean_text(step.get("name") or "") or None
        group = step_name
        for item in step.get("ingredients") or []:
            if not isinstance(item, dict):
                continue
            food = _name(item.get("food"))
            note = clean_text(item.get("note") or "")
            if item.get("is_header"):
                group = food or note or group
                continue
            amount = None if item.get("no_amount") else _number(item.get("amount"))
            if line := _line(amount, _name(item.get("unit")), food, note, group):
                ingredients.append(line)
        steps.extend(
            make_step(text, step_name)
            for paragraph in str(step.get("instruction") or "").split("\n")
            if (text := clean_text(paragraph))
        )
    working = _minutes(node.get("working_time"))
    waiting = _minutes(node.get("waiting_time"))
    return Recipe(
        name=name,
        description=clean_text(node.get("description") or "") or None,
        servings=_number(node.get("servings")) or 4,
        yield_text=clean_text(node.get("servings_text") or "") or None,
        prep_minutes=working,
        cook_minutes=waiting,
        total_minutes=(working or 0) + (waiting or 0) or None,
        ingredients=ingredients,
        steps=steps,
        tags=list(
            dict.fromkeys(_name(k) for k in node.get("keywords") or [] if _name(k))
        ),
        source=Source(
            origin=ImportOrigin.TANDOOR,
            url=node.get("source_url") or None,
            name="Tandoor",
        ),
    )


# ----- Files ---------------------------------------------------------------


def recipes_from_json(data: Any) -> list[Recipe]:
    """Return the recipes in parsed JSON: Mealie, Tandoor or schema.org."""
    if isinstance(data, list):
        return [r for item in data for r in recipes_from_json(item)]
    if not isinstance(data, dict):
        return []
    if _is_tandoor(data):
        return [recipe_from_tandoor(data)]
    if any(_is_recipe(node) for node in _walk(data)):
        return [recipe_from_node(node) for node in _walk(data) if _is_recipe(node)]
    if _is_mealie(data):
        return [recipe_from_mealie(data)]
    return []


def _from_bytes(name: str, content: bytes, depth: int) -> Iterator[Recipe]:
    lower = name.lower()
    if lower.endswith(".zip"):
        if depth >= MAX_DEPTH:
            return
        try:
            archive = zipfile.ZipFile(io.BytesIO(content))
        except zipfile.BadZipFile as err:
            raise ExportError(f"{name} is not a ZIP file") from err
        with archive:
            for info in archive.infolist():
                if info.is_dir() or info.file_size > MAX_FILE_BYTES:
                    continue
                inner = info.filename.lower()
                if not inner.endswith((".json", ".zip")):
                    continue
                yield from _from_bytes(info.filename, archive.read(info), depth + 1)
        return
    if lower.endswith(".json"):
        if len(content) > MAX_JSON_BYTES:
            return
        try:
            data = json.loads(content.decode("utf-8-sig"))
        except UnicodeDecodeError, json.JSONDecodeError:
            return
        yield from recipes_from_json(data)


def read_export(path: Path) -> list[Recipe]:
    """Return all recipes of a ``.json`` or ``.zip`` export (blocking I/O)."""
    if path.suffix.lower() not in (".json", ".zip"):
        raise ExportError("Only .json and .zip files can be imported")
    if path.stat().st_size > MAX_FILE_BYTES:
        raise ExportError("The file is too large")
    return list(_from_bytes(path.name, path.read_bytes(), 0))
