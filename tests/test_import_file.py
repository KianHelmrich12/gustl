"""Tests for importing Mealie and Tandoor exports."""

import io
import json
from pathlib import Path
from typing import Any
import zipfile

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.gustl.const import DOMAIN
from custom_components.gustl.models import ImportOrigin
from custom_components.gustl.recipes import exports
from custom_components.gustl.recipes.exports import (
    ExportError,
    read_export,
    recipes_from_json,
)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError

MEALIE: dict[str, Any] = {
    "id": "5f0c",
    "name": "Linsen-Dal",
    "slug": "linsen-dal",
    "description": "Schnell und würzig.",
    "recipeServings": 4.0,
    "recipeYield": "4 Portionen",
    "prepTime": "10 Minuten",
    "prepTimeSeconds": 600,
    "performTimeSeconds": 1500,
    "totalTimeSeconds": 2100,
    "recipeCategory": [{"id": "c1", "name": "Hauptgericht", "slug": "hauptgericht"}],
    "tags": [{"id": "t1", "name": "Vegan", "slug": "vegan"}],
    "orgURL": "https://example.com/dal",
    "recipeIngredient": [
        {
            "quantity": 200.0,
            "unit": {"id": "u1", "name": "g"},
            "food": {"id": "f1", "name": "rote Linsen"},
            "note": "gewaschen",
            "display": "200 g rote Linsen gewaschen",
            "title": "Dal",
        },
        {
            "quantity": 1.0,
            "unit": None,
            "food": {"name": "Zwiebel"},
            "note": "",
        },
        {
            "quantity": None,
            "unit": None,
            "food": None,
            "note": "",
            "originalText": "400 ml Kokosmilch",
            "title": "Zum Servieren",
        },
    ],
    "recipeInstructions": [
        {"id": "s1", "title": "", "text": "Zwiebel würfeln und anschwitzen."},
        {"id": "s2", "title": "", "text": "Linsen zugeben und 20 Minuten köcheln."},
    ],
    "notes": [{"title": "Tipp", "text": "Mit Koriander servieren."}],
}

TANDOOR: dict[str, Any] = {
    "name": "Pfannkuchen",
    "description": "",
    "keywords": [{"name": "Süß", "description": ""}, {"name": "Frühstück"}],
    "working_time": 15,
    "waiting_time": 10,
    "internal": True,
    "nutrition": None,
    "servings": 2,
    "servings_text": "Stück",
    "source_url": None,
    "steps": [
        {
            "name": "Backen",
            "instruction": "Teig ruhen lassen.\nIn der Pfanne 3 Minuten pro Seite backen.",
            "ingredients": [],
            "time": 0,
            "order": 1,
        },
        {
            "name": "Teig",
            "instruction": "Alles verrühren.",
            "ingredients": [
                {"food": {"name": "Mehl"}, "unit": {"name": "g"}, "amount": "200.0000", "note": "", "order": 0, "is_header": False, "no_amount": False},
                {"food": {"name": "Milch"}, "unit": {"name": "ml"}, "amount": 300, "note": "", "order": 1, "is_header": False, "no_amount": False},
                {"food": {"name": "Für die Pfanne"}, "unit": None, "amount": 0, "note": "", "order": 2, "is_header": True, "no_amount": True},
                {"food": {"name": "Butter"}, "unit": None, "amount": 0, "note": "zum Ausbacken", "order": 3, "is_header": False, "no_amount": True},
            ],
            "time": 0,
            "order": 0,
        },
    ],
}  # fmt: skip

SCHEMA_ORG = {
    "@context": "https://schema.org",
    "@type": "Recipe",
    "name": "Tomatensuppe",
    "recipeIngredient": ["1 kg Tomaten"],
    "recipeInstructions": "Kochen.",
}


def _zip(files: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return buffer.getvalue()


def test_mealie_recipe() -> None:
    """Structured and unparsed Mealie ingredients, times, tags and notes."""
    [recipe] = recipes_from_json(MEALIE)
    assert recipe.source.origin is ImportOrigin.MEALIE
    assert recipe.source.url == "https://example.com/dal"
    assert recipe.servings == 4
    assert (recipe.prep_minutes, recipe.cook_minutes, recipe.total_minutes) == (
        10,
        25,
        35,
    )
    assert recipe.tags == ["Vegan", "Hauptgericht"]
    assert [(i.quantity, i.unit, i.food, i.group) for i in recipe.ingredients] == [
        (200, "g", "rote Linsen", "Dal"),
        (1, None, "Zwiebel", "Dal"),
        (400, "ml", "Kokosmilch", "Zum Servieren"),
    ]
    assert recipe.ingredients[0].note == "gewaschen"
    assert recipe.steps[1].duration_s == 1200
    assert recipe.notes == "Mit Koriander servieren."


def test_mealie_text_times() -> None:
    """Mealie keeps times as free text; they are read as minutes."""
    [recipe] = recipes_from_json(
        {
            "name": "Gulasch",
            "recipeIngredient": ["500 g Rindfleisch"],
            "prepTime": "20 Minutes",
            "cookTime": "1 Hour 30 Minutes",
            "totalTime": "1 Stunde 50 Minuten",
        }
    )
    assert (recipe.prep_minutes, recipe.cook_minutes, recipe.total_minutes) == (
        20,
        90,
        110,
    )


def test_mealie_plain_strings() -> None:
    """Mealie also accepts plain strings for ingredients and steps."""
    [recipe] = recipes_from_json(
        {
            "name": "Brot",
            "recipeIngredient": ["500 g Mehl"],
            "recipeInstructions": ["Backen."],
        }
    )
    assert recipe.ingredients[0].food == "Mehl"
    assert recipe.steps[0].text == "Backen."
    assert recipe.servings == 4


def test_tandoor_recipe() -> None:
    """Steps in order, ingredients with headers and string amounts."""
    [recipe] = recipes_from_json(TANDOOR)
    assert recipe.source.origin is ImportOrigin.TANDOOR
    assert recipe.servings == 2
    assert recipe.yield_text == "Stück"
    assert (recipe.prep_minutes, recipe.cook_minutes, recipe.total_minutes) == (
        15,
        10,
        25,
    )
    assert recipe.tags == ["Süß", "Frühstück"]
    assert [s.text for s in recipe.steps] == [
        "Alles verrühren.",
        "Teig ruhen lassen.",
        "In der Pfanne 3 Minuten pro Seite backen.",
    ]
    assert recipe.steps[2].duration_s == 180
    assert [(i.quantity, i.unit, i.food, i.group) for i in recipe.ingredients] == [
        (200, "g", "Mehl", "Teig"),
        (300, "ml", "Milch", "Teig"),
        (None, None, "Butter", "Für die Pfanne"),
    ]


def test_schema_org_and_unknown_json() -> None:
    """schema.org JSON is read too; other JSON yields nothing."""
    assert [r.name for r in recipes_from_json([SCHEMA_ORG, {"foo": 1}, 3])] == [
        "Tomatensuppe"
    ]


@pytest.mark.parametrize(
    "data", [{"recipeIngredient": []}, {"steps": [{"instruction": "x"}]}]
)
def test_recipe_without_name(data: dict[str, Any]) -> None:
    """A recipe needs a name."""
    with pytest.raises(ExportError):
        recipes_from_json(data)


def test_read_export_files(tmp_path: Path) -> None:
    """A Mealie ZIP, a Tandoor ZIP of ZIPs and plain JSON."""
    mealie = tmp_path / "mealie.zip"
    mealie.write_bytes(
        _zip(
            {
                "recipes/linsen-dal/linsen-dal.json": json.dumps(MEALIE).encode(),
                "recipes/linsen-dal/images/original.webp": b"img",
                "broken.json": b"{",
                "database.json": json.dumps({"groups": []}).encode(),
            }
        )
    )
    tandoor = tmp_path / "tandoor.zip"
    tandoor.write_bytes(
        _zip(
            {
                "12.zip": _zip(
                    {"recipe.json": json.dumps(TANDOOR).encode(), "image.jpg": b"img"}
                ),
                "13.zip": _zip(
                    {"recipe.json": json.dumps(TANDOOR | {"name": "Crêpes"}).encode()}
                ),
            }
        )
    )
    plain = tmp_path / "suppe.json"
    plain.write_text(json.dumps(SCHEMA_ORG), encoding="utf-8")
    assert [r.name for r in read_export(mealie)] == ["Linsen-Dal"]
    assert [r.name for r in read_export(tandoor)] == ["Pfannkuchen", "Crêpes"]
    assert [r.name for r in read_export(plain)] == ["Tomatensuppe"]

    text = tmp_path / "rezept.txt"
    text.write_text("x")
    with pytest.raises(ExportError):
        read_export(text)
    fake = tmp_path / "fake.zip"
    fake.write_bytes(b"not a zip")
    with pytest.raises(ExportError):
        read_export(fake)


async def test_import_file_action(
    hass: HomeAssistant, init_integration: MockConfigEntry, tmp_path: Path
) -> None:
    """Import, skip duplicates, update them on request."""
    hass.config.config_dir = str(tmp_path)
    (tmp_path / "www").mkdir()
    hass.config.allowlist_external_dirs = {str(tmp_path / "www")}
    (tmp_path / "www" / "mealie.json").write_text(json.dumps([MEALIE, TANDOOR]))

    async def _import(**data: Any) -> dict[str, Any]:
        return await hass.services.async_call(
            DOMAIN,
            "import_file",
            {"path": "www/mealie.json", **data},
            blocking=True,
            return_response=True,
        )

    first = await _import()
    assert [r["name"] for r in first["created"]] == ["Linsen-Dal", "Pfannkuchen"]
    again = await _import()
    assert again == {
        "created": [],
        "updated": [],
        "skipped": ["Linsen-Dal", "Pfannkuchen"],
    }
    updated = await _import(update_existing=True)
    assert [r["id"] for r in updated["updated"]] == [r["id"] for r in first["created"]]


async def test_import_file_errors(
    hass: HomeAssistant, init_integration: MockConfigEntry, tmp_path: Path
) -> None:
    """Paths outside the allowed folders, unreadable files and empty files fail."""
    hass.config.config_dir = str(tmp_path)
    (tmp_path / "www").mkdir()
    hass.config.allowlist_external_dirs = {str(tmp_path / "www")}
    (tmp_path / "www" / "leer.json").write_text("{}")

    async def _import(path: str) -> None:
        await hass.services.async_call(
            DOMAIN, "import_file", {"path": path}, blocking=True, return_response=True
        )

    with pytest.raises(ServiceValidationError, match="may not access"):
        await _import("secrets.json")
    with pytest.raises(HomeAssistantError, match="Could not read"):
        await _import("www/fehlt.json")
    with pytest.raises(ServiceValidationError, match="No recipes"):
        await _import(str(tmp_path / "www" / "leer.json"))


def test_tolerates_odd_values(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Unknown entries are skipped, limits keep huge or deep files out."""
    [mealie] = recipes_from_json(
        {
            "name": "X",
            "recipeServings": "viele",
            "recipeIngredient": [3, {"food": None, "note": ""}],
            "recipeInstructions": [3, {"text": ""}],
        }
    )
    assert (mealie.servings, mealie.ingredients, mealie.steps) == (4, [], [])
    [tandoor] = recipes_from_json(
        {"name": "Y", "steps": [{"instruction": "", "ingredients": [3]}]}
    )
    assert (tandoor.ingredients, tandoor.steps, tandoor.total_minutes) == ([], [], None)

    deep = _zip({"a.zip": _zip({"b.zip": _zip({"c.zip": _zip({"r.json": b"{}"})})})})
    assert list(exports._from_bytes("x.zip", deep, 0)) == []
    monkeypatch.setattr(exports, "MAX_JSON_BYTES", 10)
    monkeypatch.setattr(exports, "MAX_FILE_BYTES", 400)
    big = _zip({"r.json": json.dumps(SCHEMA_ORG).encode(), "big.json": b" " * 500})
    assert list(exports._from_bytes("x.zip", big, 0)) == []
    large = tmp_path / "large.json"
    large.write_bytes(b" " * 500)
    with pytest.raises(ExportError, match="too large"):
        read_export(large)
