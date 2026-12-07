"""Extract a recipe from a web page via schema.org/Recipe JSON-LD."""

from __future__ import annotations

from html.parser import HTMLParser
import json
import logging
import re
from typing import TYPE_CHECKING, Any

from ..models import ImportOrigin, IngredientLine, Recipe, Source, Step
from .ingredients import parse_ingredient
from .text import (
    clean_text,
    extract_duration_seconds,
    extract_temperature_c,
    parse_duration_minutes,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

_LOGGER = logging.getLogger(__name__)

_NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)?")


class NoRecipeFoundError(Exception):
    """The page has no usable schema.org/Recipe data."""


class _LdJsonCollector(HTMLParser):
    """Collect the contents of all ``<script type="application/ld+json">`` tags."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[str] = []
        self._in_ld = False
        self._buffer: list[str] = []
        self.title: str | None = None
        self.site_name: str | None = None
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {k.lower(): (v or "") for k, v in attrs}
        if tag == "script" and "ld+json" in attributes.get("type", "").lower():
            self._in_ld = True
            self._buffer = []
        elif tag == "title":
            self._in_title = True
        elif tag == "meta" and attributes.get("property") == "og:site_name":
            self.site_name = attributes.get("content") or None

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._in_ld:
            self.blocks.append("".join(self._buffer))
            self._in_ld = False
        elif tag == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_ld:
            self._buffer.append(data)
        elif self._in_title and self.title is None and data.strip():
            self.title = data.strip()


class _TextCollector(HTMLParser):
    """Collect the visible text of a page, without scripts and page chrome."""

    _SKIP = frozenset(
        {
            "script",
            "style",
            "noscript",
            "template",
            "svg",
            "nav",
            "header",
            "footer",
            "aside",
            "form",
            "iframe",
        }
    )
    _BLOCK = frozenset(
        {
            "p",
            "div",
            "li",
            "br",
            "tr",
            "h1",
            "h2",
            "h3",
            "h4",
            "h5",
            "h6",
            "section",
            "article",
            "ul",
            "ol",
        }
    )

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self._SKIP:
            self._skip += 1
        elif tag in self._BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self._SKIP and self._skip:
            self._skip -= 1
        elif tag in self._BLOCK:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self._skip:
            self.parts.append(data)


def page_text(html_text: str, *, max_chars: int = 20000) -> str:
    """Return the readable text of a page, one block per line."""
    collector = _TextCollector()
    collector.feed(html_text)
    lines = (
        re.sub(r"[ \t\r\f\v]+", " ", line).strip()
        for line in "".join(collector.parts).split("\n")
    )
    return "\n".join(line for line in lines if line)[:max_chars]


def _loads_lenient(block: str) -> Any:
    text = block.strip()
    text = re.sub(r"^\s*(<!--|//\s*<!\[CDATA\[|<!\[CDATA\[)", "", text)
    text = re.sub(r"(-->|//\s*\]\]>|\]\]>)\s*$", "", text).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Some sites put raw control characters into strings.
        try:
            return json.loads(text, strict=False)
        except json.JSONDecodeError:
            _LOGGER.debug("Skipping invalid JSON-LD block")
            return None


def _is_recipe(node: dict[str, Any]) -> bool:
    types = node.get("@type")
    if isinstance(types, str):
        types = [types]
    return isinstance(types, list) and any(
        isinstance(t, str) and t.split("/")[-1].lower() == "recipe" for t in types
    )


def _walk(node: Any) -> Iterator[dict[str, Any]]:
    """Yield all dict nodes of a JSON-LD document, depth first."""
    if isinstance(node, list):
        for item in node:
            yield from _walk(item)
    elif isinstance(node, dict):
        yield node
        for key in ("@graph", "mainEntity", "mainEntityOfPage", "itemListElement"):
            if key in node:
                yield from _walk(node[key])


def find_recipe_nodes(html_text: str) -> tuple[list[dict[str, Any]], _LdJsonCollector]:
    """Return all schema.org/Recipe nodes of a page."""
    collector = _LdJsonCollector()
    collector.feed(html_text)
    collector.close()
    nodes = [
        node
        for block in collector.blocks
        for node in _walk(_loads_lenient(block))
        if _is_recipe(node)
    ]
    return nodes, collector


def _text_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [p.strip() for p in value.split(",") if p.strip()]
    if isinstance(value, list):
        return [clean_text(v) for v in value if isinstance(v, str) and clean_text(v)]
    return []


def _first_text(value: Any) -> str | None:
    if isinstance(value, list):
        value = next((v for v in value if v), None)
    if isinstance(value, dict):
        value = value.get("name")
    text = clean_text(value)
    return text or None


def _image_url(value: Any) -> str | None:
    if isinstance(value, list):
        for item in value:
            if url := _image_url(item):
                return url
        return None
    if isinstance(value, dict):
        return _image_url(value.get("url") or value.get("contentUrl"))
    if isinstance(value, str) and value.startswith(("http://", "https://")):
        return value
    return None


def _servings(value: Any) -> tuple[float | None, str | None]:
    """Return servings and the original yield text from ``recipeYield``."""
    if isinstance(value, list):
        texts = [str(v) for v in value if v not in (None, "")]
        # Prefer a plain number, e.g. ["4", "4 Portionen"].
        for text in texts:
            if (match := _NUMBER_RE.search(text)) is not None:
                return float(match.group().replace(",", ".")), texts[-1]
        return None, texts[-1] if texts else None
    if isinstance(value, int | float):
        return float(value), None
    if isinstance(value, str) and value.strip():
        if (match := _NUMBER_RE.search(value)) is not None:
            return float(match.group().replace(",", ".")), value.strip()
        return None, value.strip()
    return None, None


def make_step(text: str, group: str | None = None) -> Step:
    """Return a step with the timer and temperature found in its text."""
    return Step(
        text=text,
        duration_s=extract_duration_seconds(text),
        temperature_c=extract_temperature_c(text),
        group=group,
    )


def _steps(value: Any, group: str | None = None) -> list[Step]:
    if value is None:
        return []
    if isinstance(value, str):
        text = clean_text(value)
        # One string with several paragraphs or numbered lines.
        parts = [p.strip() for p in re.split(r"\n+|(?<=\.)\s+(?=\d+\.\s)", value)]
        parts = [clean_text(p) for p in parts if clean_text(p)]
        return [make_step(p, group) for p in (parts or [text]) if p]
    if isinstance(value, list):
        return [step for item in value for step in _steps(item, group)]
    if isinstance(value, dict):
        node_type = str(value.get("@type", "")).split("/")[-1]
        if node_type == "HowToSection" or "itemListElement" in value:
            return _steps(value.get("itemListElement"), _first_text(value.get("name")))
        text = clean_text(value.get("text") or value.get("name") or "")
        return [make_step(text, group)] if text else []
    return []


def ingredient_lines(value: Any) -> list[IngredientLine]:
    """Parse ingredient lines; headings such as "Für den Teig:" become groups."""
    lines: list[IngredientLine] = []
    group: str | None = None
    if isinstance(value, str):
        value = [v for v in value.split("\n") if v.strip()]
    if not isinstance(value, list):
        return lines
    for item in value:
        # Rare: {"@type": "HowToSupply", "name": ...} instead of a string.
        entry = item.get("name") or item.get("text") if isinstance(item, dict) else item
        text = clean_text(entry)
        if not text:
            continue
        # Headings such as "Für den Teig:" used as group labels.
        if text.endswith(":") and not any(c.isdigit() for c in text):
            group = text.rstrip(":").strip()
            continue
        lines.append(parse_ingredient(text, group=group))
    return lines


def _nutrition(value: Any) -> dict[str, str] | None:
    if not isinstance(value, dict):
        return None
    result = {
        key: clean_text(val)
        for key, val in value.items()
        if not key.startswith("@") and isinstance(val, str | int | float)
    }
    return result or None


def recipe_from_node(node: dict[str, Any], *, url: str | None = None) -> Recipe:
    """Map a schema.org/Recipe node to a Recipe."""
    name = clean_text(node.get("name") or node.get("headline"))
    if not name:
        raise NoRecipeFoundError("Recipe without a name")
    servings, yield_text = _servings(node.get("recipeYield") or node.get("yield"))
    tags: list[str] = []
    for key in ("keywords", "recipeCategory", "recipeCuisine"):
        for tag in _text_list(node.get(key)):
            if tag.lower() not in {t.lower() for t in tags}:
                tags.append(tag)
    source_name = _first_text(node.get("publisher")) or _first_text(node.get("author"))
    return Recipe(
        name=name,
        description=clean_text(node.get("description")) or None,
        servings=servings or 4,
        yield_text=yield_text,
        prep_minutes=parse_duration_minutes(node.get("prepTime")),
        cook_minutes=parse_duration_minutes(node.get("cookTime")),
        total_minutes=parse_duration_minutes(node.get("totalTime")),
        ingredients=ingredient_lines(
            node.get("recipeIngredient") or node.get("ingredients")
        ),
        steps=_steps(node.get("recipeInstructions")),
        tags=tags,
        cuisine=_first_text(node.get("recipeCuisine")),
        course=_first_text(node.get("recipeCategory")),
        image_url=_image_url(node.get("image")),
        source=Source(origin=ImportOrigin.URL, url=url, name=source_name),
        nutrition=_nutrition(node.get("nutrition")),
    )


def parse_recipe_html(html_text: str, *, url: str | None = None) -> Recipe:
    """Return the recipe of a page, preferring the most complete JSON-LD node."""
    nodes, collector = find_recipe_nodes(html_text)
    if not nodes:
        raise NoRecipeFoundError("No schema.org/Recipe JSON-LD found")
    node = max(
        nodes,
        key=lambda n: (
            bool(n.get("recipeIngredient")),
            bool(n.get("recipeInstructions")),
        ),
    )
    recipe = recipe_from_node(node, url=url)
    if recipe.source.name is None:
        recipe.source.name = collector.site_name
    return recipe
