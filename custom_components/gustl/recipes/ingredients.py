"""Parse and format ingredient lines such as ``1 ½ EL Olivenöl, kalt gepresst``."""

from __future__ import annotations

from fractions import Fraction
import re
import unicodedata

from ..models import IngredientLine
from .units import ALIASES_BY_LENGTH, is_fractional, lookup_unit, to_metric, unit_label

_UNICODE_FRACTIONS = {
    "½": "1/2", "⅓": "1/3", "⅔": "2/3", "¼": "1/4", "¾": "3/4", "⅕": "1/5",
    "⅖": "2/5", "⅗": "3/5", "⅘": "4/5", "⅙": "1/6", "⅚": "5/6", "⅛": "1/8",
    "⅜": "3/8", "⅝": "5/8", "⅞": "7/8",
}  # fmt: skip

_NUMBER = r"\d+\s+\d+/\d+|\d+/\d+|\d+(?:[.,]\d+)?"
_QUANTITY_RE = re.compile(
    rf"^\s*(?P<q1>{_NUMBER})(?:\s*(?:-|–|—|bis|to)\s*(?P<q2>{_NUMBER}))?\s*",
    re.IGNORECASE,
)
_UNIT_RE = re.compile(
    r"^(?P<unit>"
    + "|".join(re.escape(a) for a in ALIASES_BY_LENGTH)
    + r")\.?(?=\s|$|\.|,|\))",
    re.IGNORECASE,
)
_OPTIONAL_RE = re.compile(
    r"\b(optional|nach belieben|nach geschmack|to taste|if desired)\b", re.IGNORECASE
)
_PAREN_RE = re.compile(r"\(([^)]*)\)")
_SPACES_RE = re.compile(r"\s+")


def _normalize_fractions(text: str) -> str:
    for char, repl in _UNICODE_FRACTIONS.items():
        # "1½" -> "1 1/2", "½" -> "1/2"
        text = re.sub(rf"(\d){char}", rf"\1 {repl}", text)
        text = text.replace(char, repl)
    return text.replace("⁄", "/")


def parse_number(text: str) -> float:
    """Parse ``1``, ``0,5``, ``1/2`` or ``1 1/2`` into a float."""
    text = text.strip().replace(",", ".")
    total = Fraction(0)
    for part in text.split():
        total += Fraction(part)
    return float(total)


def food_key(food: str) -> str:
    """Return a normalized key to group the same food, e.g. ``möhren`` → ``mohre``."""
    text = unicodedata.normalize("NFKD", food.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    words = [w for w in text.split() if w]
    if not words:
        return ""
    # Group singular and plural: strip common German/English plural endings
    # from the last (head) word.
    head = words[-1]
    for suffix in ("en", "es", "n", "s", "e"):
        if len(head) > 4 and head.endswith(suffix):
            head = head[: -len(suffix)]
            break
    words[-1] = head
    return "_".join(words)


def parse_ingredient(raw: str, *, group: str | None = None) -> IngredientLine:
    """Parse an ingredient line into its parts."""
    text = _SPACES_RE.sub(" ", _normalize_fractions(raw)).strip()
    quantity: float | None = None
    quantity_max: float | None = None
    unit: str | None = None

    if match := _QUANTITY_RE.match(text):
        try:
            quantity = parse_number(match["q1"])
            if match["q2"]:
                quantity_max = parse_number(match["q2"])
        except ValueError, ZeroDivisionError:
            quantity = quantity_max = None
        else:
            text = text[match.end() :]

    if unit_match := _UNIT_RE.match(text):
        unit = lookup_unit(unit_match["unit"])
        text = text[unit_match.end() :].lstrip(" .")

    notes = [p.strip() for p in _PAREN_RE.findall(text) if p.strip()]
    text = _PAREN_RE.sub("", text)

    food, _, rest = text.partition(",")
    if rest.strip():
        notes.append(rest.strip())
    food = food.strip(" -–")

    optional = bool(_OPTIONAL_RE.search(raw))
    if quantity_max is not None:
        quantity_max, _ = to_metric(quantity_max, unit)
    quantity, unit = to_metric(quantity, unit)

    return IngredientLine(
        raw=raw.strip(),
        quantity=quantity,
        quantity_max=quantity_max,
        unit=unit,
        food=food or raw.strip(),
        food_key=food_key(food or raw),
        note="; ".join(notes) or None,
        group=group,
        optional=optional,
    )


_NICE_FRACTIONS = {
    Fraction(1, 4): "¼", Fraction(1, 3): "⅓", Fraction(1, 2): "½",
    Fraction(2, 3): "⅔", Fraction(3, 4): "¾", Fraction(1, 8): "⅛",
}  # fmt: skip


def format_quantity(quantity: float, unit: str | None, language: str = "de") -> str:
    """Format a quantity for display: fractions for spoons, rounding for grams."""
    if is_fractional(unit):
        whole = int(quantity)
        rest = Fraction(quantity - whole).limit_denominator(8)
        if rest == 0:
            return str(whole)
        if (symbol := _NICE_FRACTIONS.get(rest)) is not None:
            return f"{whole}{symbol}" if whole else symbol
    value: float
    if quantity >= 100:
        value = round(quantity / 5) * 5
    elif quantity >= 10:
        value = round(quantity)
    else:
        value = round(quantity, 1)
    if value == int(value):
        return str(int(value))
    text = f"{value:g}"
    return text.replace(".", ",") if language.startswith("de") else text


def format_ingredient(
    line: IngredientLine, language: str = "de", *, with_note: bool = True
) -> str:
    """Format an ingredient line for display, e.g. ``200 g Mehl (gesiebt)``."""
    parts: list[str] = []
    if line.quantity is not None:
        qty = format_quantity(line.quantity, line.unit, language)
        if line.quantity_max is not None:
            qty += "–" + format_quantity(line.quantity_max, line.unit, language)
        parts.append(qty)
        if line.unit:
            parts.append(
                unit_label(line.unit, line.quantity_max or line.quantity, language)
            )
    elif line.unit:
        parts.append(unit_label(line.unit, None, language))
    parts.append(line.food)
    text = " ".join(parts)
    if with_note and line.note:
        text += f" ({line.note})"
    return text
