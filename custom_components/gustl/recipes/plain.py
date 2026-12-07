"""Read a pasted recipe text with "Zutaten" and "Zubereitung" sections, without AI."""

from __future__ import annotations

import re

from ..models import ImportOrigin, Recipe, Source
from .jsonld import ingredient_lines, make_step
from .text import clean_text

_INGREDIENTS_RE = re.compile(r"^(?:zutaten|ingredients)\b", re.IGNORECASE)
_STEPS_RE = re.compile(
    r"^(?:zubereitung|anleitung|schritte|so geht['’]?s|arbeitsschritte|"
    r"instructions|directions|method|steps|preparation)\b",
    re.IGNORECASE,
)
_SERVINGS_RE = re.compile(
    r"(\d+(?:[.,]\d+)?)\s*(?:portionen|portion|personen|person|servings|people)\b",
    re.IGNORECASE,
)
# Bullets and step numbers: "- ", "• ", "* ", "1. ", "2) ".
_BULLET_RE = re.compile(r"^(?:[-•*·]\s*|\d{1,2}[.)]\s+)")


def _is_heading(line: str, pattern: re.Pattern[str]) -> bool:
    """Return whether the line is a heading such as "Zutaten für 4 Portionen:"."""
    return bool(pattern.match(line)) and len(line) <= 60


def _servings(line: str) -> float | None:
    if (match := _SERVINGS_RE.search(line)) is None:
        return None
    value = float(match.group(1).replace(",", "."))
    return value if 0 < value <= 100 else None


def recipe_from_plain_text(text: str, *, servings: float) -> Recipe | None:
    """Return the recipe of a text with headed sections, or ``None``.

    The first line is the name; the lines below a heading such as "Zutaten:"
    are ingredients and those below "Zubereitung:" are steps. Texts without
    these headings need the AI.
    """
    lines = [clean_text(line) for line in text.splitlines()]
    lines = [line for line in lines if line]
    if not lines or _is_heading(lines[0], _INGREDIENTS_RE):
        return None
    name = lines[0].rstrip(":")
    sections: dict[str, list[str]] = {"intro": [], "ingredients": [], "steps": []}
    current = "intro"
    recipe_servings = servings
    for line in lines[1:]:
        if _is_heading(line, _INGREDIENTS_RE):
            current = "ingredients"
            recipe_servings = _servings(line) or recipe_servings
            continue
        if _is_heading(line, _STEPS_RE):
            current = "steps"
            continue
        if current == "intro" and len(line) <= 40 and (value := _servings(line)):
            # "Für 4 Personen" below the name.
            recipe_servings = value
            continue
        sections[current].append(_BULLET_RE.sub("", line).strip())
    ingredients = ingredient_lines([line for line in sections["ingredients"] if line])
    steps = [make_step(line) for line in sections["steps"] if line]
    if not ingredients or not steps:
        return None
    return Recipe(
        name=name,
        description=" ".join(sections["intro"]) or None,
        servings=recipe_servings,
        ingredients=ingredients,
        steps=steps,
        source=Source(origin=ImportOrigin.TEXT),
    )
