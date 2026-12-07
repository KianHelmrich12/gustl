"""Assign foods to supermarket aisles."""

from __future__ import annotations

from enum import StrEnum

from .ingredients import food_key


class Aisle(StrEnum):
    """Supermarket sections, in a typical walking order."""

    PRODUCE = "produce"
    BAKERY = "bakery"
    DAIRY = "dairy"
    MEAT_FISH = "meat_fish"
    FROZEN = "frozen"
    DRY_GOODS = "dry_goods"
    SPICES = "spices"
    CANNED = "canned"
    BEVERAGES = "beverages"
    HOUSEHOLD = "household"
    OTHER = "other"


DEFAULT_AISLE_ORDER: tuple[Aisle, ...] = tuple(Aisle)

# Word stems (normalized like food keys) per aisle. Matched against every word
# of a food key, so "rote_zwiebel" finds "zwiebel".
_KEYWORDS: dict[Aisle, tuple[str, ...]] = {
    Aisle.PRODUCE: (
        "apfel", "aepfel", "banane", "birne", "zitrone", "limette", "orange", "beere",
        "erdbeere", "tomate", "gurke", "paprika", "zwiebel", "schalotte", "knoblauch",
        "karotte", "mohre", "mohren", "kartoffel", "zucchini", "aubergine", "salat",
        "spinat", "brokkoli", "blumenkohl", "kohl", "lauch", "porree", "sellerie",
        "pilz", "champignon", "ingwer", "petersilie", "basilikum", "schnittlauch",
        "koriander", "minze", "rosmarin", "thymian", "dill", "avocado", "kurbis",
        "fenchel", "radieschen", "rucola", "mais", "erbse", "bohne", "chili",
        "apple", "banana", "pear", "lemon", "lime", "berry", "tomato", "cucumber",
        "pepper", "onion", "shallot", "garlic", "carrot", "potato", "zucchini",
        "eggplant", "lettuce", "spinach", "broccoli", "cauliflower", "cabbage",
        "leek", "celery", "mushroom", "ginger", "parsley", "basil", "chive",
        "cilantro", "coriander", "mint", "rosemary", "thyme", "pumpkin", "squash",
    ),
    Aisle.BAKERY: ("brot", "brotchen", "baguette", "toast", "bread", "bun", "roll", "tortilla", "wrap"),
    Aisle.DAIRY: (
        "milch", "sahne", "schmand", "creme", "joghurt", "quark", "butter", "kase",
        "feta", "mozzarella", "parmesan", "ricotta", "mascarpone", "ei", "eier",
        "milk", "cream", "yogurt", "yoghurt", "cheese", "egg", "tofu",
    ),
    Aisle.MEAT_FISH: (
        "fleisch", "hackfleisch", "hack", "rind", "schwein", "hahnchen", "huhn",
        "pute", "speck", "schinken", "wurst", "lachs", "thunfisch", "fisch",
        "garnele", "beef", "pork", "chicken", "turkey", "bacon", "ham", "sausage",
        "salmon", "tuna", "fish", "shrimp", "prawn", "meat",
    ),
    Aisle.FROZEN: ("tiefkuhl", "tk", "frozen"),
    Aisle.DRY_GOODS: (
        "mehl", "zucker", "reis", "nudel", "pasta", "spaghetti", "penne", "linse",
        "haferflocke", "grieß", "griess", "couscous", "bulgur", "quinoa", "backpulver",
        "hefe", "nuss", "mandel", "walnuss", "honig", "ol", "olivenol", "essig",
        "flour", "sugar", "rice", "noodle", "lentil", "oat", "yeast", "nut",
        "almond", "walnut", "honey", "oil", "vinegar", "sauce", "sosse", "senf", "mustard",
    ),
    Aisle.SPICES: (
        "salz", "pfeffer", "paprikapulver", "curry", "zimt", "muskat", "kreuzkummel",
        "kurkuma", "oregano", "lorbeer", "vanille", "brühe", "bruhe", "gewurz",
        "salt", "cinnamon", "nutmeg", "cumin", "turmeric", "bay", "vanilla", "stock",
        "broth", "spice",
    ),
    Aisle.CANNED: ("dose", "passata", "tomatenmark", "kokosmilch", "canned", "coconut_milk"),
    Aisle.BEVERAGES: ("wein", "bier", "saft", "wasser", "wine", "beer", "juice", "water"),
}  # fmt: skip

_INDEX: dict[str, Aisle] = {
    food_key(word): aisle for aisle, words in _KEYWORDS.items() for word in words
}


def classify_aisle(key: str) -> Aisle:
    """Return the aisle of a food key, or ``Aisle.OTHER``."""
    if key in _INDEX:
        return _INDEX[key]
    words = key.split("_")
    # Most specific (last) word first: "tomaten_mark" → mark? no → tomate.
    for word in reversed(words):
        if (aisle := _INDEX.get(food_key(word))) is not None:
            return aisle
    # Compound German words: "olivenol" contains "ol", "kirschtomate" contains "tomate".
    for stem, aisle in sorted(_INDEX.items(), key=lambda kv: -len(kv[0])):
        if len(stem) >= 4 and stem in key:
            return aisle
    return Aisle.OTHER
