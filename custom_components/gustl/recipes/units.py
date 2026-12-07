"""Units of measure for ingredients.

Every unit has a canonical code (``g``, ``ml``, ``tbsp`` …). Imperial units are
converted to metric on import, kitchen measures such as spoons and pinches are
kept, because that is how German and English recipes use them.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Dimension(StrEnum):
    """What a unit measures. Only units of the same dimension can be summed."""

    MASS = "mass"
    VOLUME = "volume"
    COUNT = "count"


@dataclass(frozen=True, slots=True)
class UnitInfo:
    """Description of a canonical unit."""

    code: str
    dimension: Dimension
    # Factor to the base unit of the dimension (g, ml, piece-like units: 1).
    factor: float
    de: tuple[str, str]  # singular, plural
    en: tuple[str, str]
    # Whether quantities are shown as fractions (½ TL) rather than decimals.
    fractional: bool = False
    # Units that are converted into another unit on import.
    metric_target: str | None = None


_UNITS: tuple[UnitInfo, ...] = (
    UnitInfo("mg", Dimension.MASS, 0.001, ("mg", "mg"), ("mg", "mg")),
    UnitInfo("g", Dimension.MASS, 1, ("g", "g"), ("g", "g")),
    UnitInfo("kg", Dimension.MASS, 1000, ("kg", "kg"), ("kg", "kg")),
    UnitInfo(
        "oz", Dimension.MASS, 28.3495, ("oz", "oz"), ("oz", "oz"), metric_target="g"
    ),
    UnitInfo(
        "lb", Dimension.MASS, 453.592, ("lb", "lb"), ("lb", "lb"), metric_target="g"
    ),
    UnitInfo("ml", Dimension.VOLUME, 1, ("ml", "ml"), ("ml", "ml")),
    UnitInfo("cl", Dimension.VOLUME, 10, ("cl", "cl"), ("cl", "cl")),
    UnitInfo("dl", Dimension.VOLUME, 100, ("dl", "dl"), ("dl", "dl")),
    UnitInfo("l", Dimension.VOLUME, 1000, ("l", "l"), ("l", "l")),
    UnitInfo("tsp", Dimension.VOLUME, 5, ("TL", "TL"), ("tsp", "tsp"), fractional=True),
    UnitInfo(
        "tbsp", Dimension.VOLUME, 15, ("EL", "EL"), ("tbsp", "tbsp"), fractional=True
    ),
    UnitInfo(
        "cup",
        Dimension.VOLUME,
        240,
        ("Tasse", "Tassen"),
        ("cup", "cups"),
        fractional=True,
        metric_target="ml",
    ),
    UnitInfo(
        "fl_oz",
        Dimension.VOLUME,
        29.5735,
        ("fl oz", "fl oz"),
        ("fl oz", "fl oz"),
        metric_target="ml",
    ),
    UnitInfo(
        "pinch",
        Dimension.COUNT,
        1,
        ("Prise", "Prisen"),
        ("pinch", "pinches"),
        fractional=True,
    ),
    UnitInfo(
        "piece",
        Dimension.COUNT,
        1,
        ("Stück", "Stück"),
        ("piece", "pieces"),
        fractional=True,
    ),
    UnitInfo(
        "clove",
        Dimension.COUNT,
        1,
        ("Zehe", "Zehen"),
        ("clove", "cloves"),
        fractional=True,
    ),
    UnitInfo(
        "bunch",
        Dimension.COUNT,
        1,
        ("Bund", "Bund"),
        ("bunch", "bunches"),
        fractional=True,
    ),
    UnitInfo(
        "can", Dimension.COUNT, 1, ("Dose", "Dosen"), ("can", "cans"), fractional=True
    ),
    UnitInfo(
        "pack",
        Dimension.COUNT,
        1,
        ("Packung", "Packungen"),
        ("pack", "packs"),
        fractional=True,
    ),
    UnitInfo(
        "slice",
        Dimension.COUNT,
        1,
        ("Scheibe", "Scheiben"),
        ("slice", "slices"),
        fractional=True,
    ),
    UnitInfo(
        "sprig",
        Dimension.COUNT,
        1,
        ("Zweig", "Zweige"),
        ("sprig", "sprigs"),
        fractional=True,
    ),
    UnitInfo(
        "handful",
        Dimension.COUNT,
        1,
        ("Handvoll", "Handvoll"),
        ("handful", "handfuls"),
        fractional=True,
    ),
    UnitInfo(
        "cube",
        Dimension.COUNT,
        1,
        ("Würfel", "Würfel"),
        ("cube", "cubes"),
        fractional=True,
    ),
    UnitInfo(
        "leaf",
        Dimension.COUNT,
        1,
        ("Blatt", "Blätter"),
        ("leaf", "leaves"),
        fractional=True,
    ),
    UnitInfo(
        "stalk",
        Dimension.COUNT,
        1,
        ("Stange", "Stangen"),
        ("stalk", "stalks"),
        fractional=True,
    ),
    UnitInfo(
        "glass",
        Dimension.COUNT,
        1,
        ("Glas", "Gläser"),
        ("jar", "jars"),
        fractional=True,
    ),
    UnitInfo(
        "bag",
        Dimension.COUNT,
        1,
        ("Beutel", "Beutel"),
        ("bag", "bags"),
        fractional=True,
    ),
)

UNITS: dict[str, UnitInfo] = {u.code: u for u in _UNITS}

# Spellings found in recipes, lower case, without a trailing dot.
_ALIASES: dict[str, str] = {
    "mg": "mg", "milligramm": "mg", "milligram": "mg", "milligrams": "mg",
    "g": "g", "gr": "g", "gramm": "g", "gram": "g", "grams": "g", "gramme": "g",
    "kg": "kg", "kilo": "kg", "kilogramm": "kg", "kilogram": "kg", "kilograms": "kg",
    "oz": "oz", "ounce": "oz", "ounces": "oz", "unze": "oz", "unzen": "oz",
    "lb": "lb", "lbs": "lb", "pound": "lb", "pounds": "lb", "pfund": "lb",
    "ml": "ml", "milliliter": "ml", "millilitre": "ml", "milliliters": "ml", "millilitres": "ml",
    "cl": "cl", "zentiliter": "cl", "centiliter": "cl",
    "dl": "dl", "deziliter": "dl", "deciliter": "dl",
    "l": "l", "liter": "l", "litre": "l", "liters": "l", "litres": "l", "ltr": "l",
    "tl": "tsp", "teelöffel": "tsp", "tsp": "tsp", "teaspoon": "tsp", "teaspoons": "tsp", "t": "tsp",
    "el": "tbsp", "esslöffel": "tbsp", "tbsp": "tbsp", "tbs": "tbsp", "tablespoon": "tbsp", "tablespoons": "tbsp",
    "cup": "cup", "cups": "cup", "tasse": "cup", "tassen": "cup", "becher": "cup",
    "fl oz": "fl_oz", "fl. oz": "fl_oz", "fluid ounce": "fl_oz", "fluid ounces": "fl_oz",
    "prise": "pinch", "prisen": "pinch", "pinch": "pinch", "pinches": "pinch", "msp": "pinch", "messerspitze": "pinch",
    "stück": "piece", "stk": "piece", "st": "piece", "piece": "piece", "pieces": "piece", "pc": "piece", "pcs": "piece",
    "zehe": "clove", "zehen": "clove", "clove": "clove", "cloves": "clove",
    "bund": "bunch", "bunch": "bunch", "bunches": "bunch", "bd": "bunch",
    "dose": "can", "dosen": "can", "can": "can", "cans": "can", "tin": "can", "tins": "can",
    "packung": "pack", "packungen": "pack", "pck": "pack", "pkg": "pack", "pack": "pack", "packs": "pack", "päckchen": "pack", "pk": "pack",
    "scheibe": "slice", "scheiben": "slice", "slice": "slice", "slices": "slice",
    "zweig": "sprig", "zweige": "sprig", "sprig": "sprig", "sprigs": "sprig",
    "handvoll": "handful", "handful": "handful", "handfuls": "handful",
    "würfel": "cube", "cube": "cube", "cubes": "cube",
    "blatt": "leaf", "blätter": "leaf", "leaf": "leaf", "leaves": "leaf",
    "stange": "stalk", "stangen": "stalk", "stalk": "stalk", "stalks": "stalk",
    "glas": "glass", "gläser": "glass", "jar": "glass", "jars": "glass",
    "beutel": "bag", "bag": "bag", "bags": "bag", "tüte": "bag",
}  # fmt: skip

# Longest aliases first, so "fl oz" wins over "fl".
ALIASES_BY_LENGTH: tuple[str, ...] = tuple(sorted(_ALIASES, key=lambda a: (-len(a), a)))


def lookup_unit(token: str) -> str | None:
    """Return the canonical unit code for a spelling, or None."""
    return _ALIASES.get(token.strip().rstrip(".").lower())


def to_metric(
    quantity: float | None, unit: str | None
) -> tuple[float | None, str | None]:
    """Convert imperial units to their metric counterpart."""
    if unit is None or (info := UNITS.get(unit)) is None or info.metric_target is None:
        return quantity, unit
    if quantity is None:
        return None, info.metric_target
    target = UNITS[info.metric_target]
    return quantity * info.factor / target.factor, target.code


def to_base(quantity: float, unit: str | None) -> tuple[float, Dimension | None]:
    """Return a quantity in the base unit of its dimension (g or ml)."""
    if unit is None or (info := UNITS.get(unit)) is None:
        return quantity, None
    if info.dimension is Dimension.COUNT:
        return quantity, None
    return quantity * info.factor, info.dimension


def dimension(unit: str | None) -> Dimension | None:
    """Return the dimension of a unit."""
    if unit is None or (info := UNITS.get(unit)) is None:
        return None
    return info.dimension


def best_unit(quantity: float, dim: Dimension) -> tuple[float, str]:
    """Return a readable unit for a base quantity (g → kg, ml → l)."""
    if dim is Dimension.MASS:
        return (quantity / 1000, "kg") if quantity >= 1000 else (quantity, "g")
    return (quantity / 1000, "l") if quantity >= 1000 else (quantity, "ml")


def unit_label(unit: str | None, quantity: float | None, language: str) -> str:
    """Return the display label of a unit in a language."""
    if unit is None:
        return ""
    if (info := UNITS.get(unit)) is None:
        return unit
    singular, plural = info.de if language.startswith("de") else info.en
    if quantity is not None and quantity > 1:
        return plural
    return singular


def is_fractional(unit: str | None) -> bool:
    """Return whether quantities of a unit read best as fractions."""
    if unit is None:
        return True
    info = UNITS.get(unit)
    return info.fractional if info else False
