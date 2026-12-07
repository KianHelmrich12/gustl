"""Check recipes against diets, exclusions and dislikes."""

from __future__ import annotations

from collections.abc import Iterable

from ..const import Diet
from ..models import Recipe
from .ingredients import food_key

_MEAT = (
    "fleisch", "hack", "rind", "schwein", "kalb", "lamm", "hahnchen", "huhn", "hahn",
    "pute", "ente", "gans", "speck", "schinken", "salami", "wurst", "chorizo", "bacon",
    "beef", "pork", "veal", "lamb", "chicken", "turkey", "duck", "ham", "sausage",
    "meat", "mince", "steak", "prosciutto", "pancetta", "gelatine", "gelatin",
    "huhner", "geflugel", "rinder", "schweine", "kalbs", "poultry",
)  # fmt: skip
_FISH = (
    "fisch", "lachs", "thunfisch", "forelle", "kabeljau", "sardelle", "garnele",
    "krabbe", "muschel", "tintenfisch", "fish", "salmon", "tuna", "trout", "cod",
    "anchovy", "anchovi", "shrimp", "prawn", "crab", "mussel", "squid",
    "fischsauce", "fish_sauce",
)  # fmt: skip
_ANIMAL = (
    "milch", "sahne", "butter", "kase", "joghurt", "quark", "schmand", "creme_fraiche",
    "mascarpone", "ricotta", "mozzarella", "parmesan", "feta", "ei", "eier", "eigelb",
    "eiweiss", "honig", "milk", "cream", "cheese", "yogurt", "yoghurt", "egg",
    "honey", "ghee",
)  # fmt: skip
# Plant-based variants that contain an animal word.
_PLANT_MARKERS = ("vegan", "pflanzlich", "hafer", "soja", "mandel", "kokos", "nuss", "kakao", "oat", "soy", "almond", "coconut", "peanut", "cocoa", "plant")  # fmt: skip

_DIET_TAGS: dict[Diet, tuple[str, ...]] = {
    Diet.VEGAN: ("vegan",),
    Diet.VEGETARIAN: ("vegetarisch", "vegetarian", "veggie", "vegan"),
    Diet.PESCETARIAN: ("pescetarisch", "pescetarian", "vegetarisch", "vegetarian", "vegan"),
}  # fmt: skip


def _contains(key: str, words: Iterable[str]) -> bool:
    parts = key.split("_")
    # Keys of the last word lose plural endings ("hähnchen" → "hahnch"), so also
    # match word starts.
    return any(
        word in parts
        or (len(word) >= 5 and word in key)
        or (len(word) >= 4 and any(part.startswith(word) for part in parts))
        for word in words
    )


def _is_plant_variant(key: str) -> bool:
    return any(marker in key for marker in _PLANT_MARKERS)


def ingredient_allowed(key: str, diet: Diet) -> bool:
    """Return whether a food (by key) fits a diet."""
    if diet in (Diet.OMNIVORE, Diet.FLEXITARIAN):
        return True
    if _is_plant_variant(key):
        return True
    if _contains(key, _MEAT):
        return False
    if diet is Diet.PESCETARIAN:
        return True
    if _contains(key, _FISH):
        return False
    return not (diet is Diet.VEGAN and _contains(key, _ANIMAL))


def fits_diet(recipe: Recipe, diet: Diet) -> bool:
    """Return whether a recipe fits a diet.

    A matching tag (e.g. "vegan") is trusted; otherwise every ingredient is checked.
    """
    if diet in (Diet.OMNIVORE, Diet.FLEXITARIAN):
        return True
    tags = {t.casefold() for t in recipe.tags}
    if any(tag in tags for tag in _DIET_TAGS[diet]):
        return True
    return all(ingredient_allowed(line.food_key, diet) for line in recipe.ingredients)


def matches_any(recipe: Recipe, terms: Iterable[str]) -> list[str]:
    """Return the terms (e.g. exclusions) that occur in a recipe's ingredients."""
    found: list[str] = []
    keys = [line.food_key for line in recipe.ingredients]
    texts = [line.raw.casefold() for line in recipe.ingredients]
    for term in terms:
        if not term.strip():
            continue
        normalized = food_key(term)
        if any(normalized and normalized in key for key in keys) or any(
            term.strip().casefold() in text for text in texts
        ):
            found.append(term)
    return found
