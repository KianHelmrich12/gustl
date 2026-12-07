# Gustl – Recherche & Architekturvorschlag

Stand: 2026-12-07 · Ziel: Home Assistant **2026.12** · Status: **Entwurf, wartet auf Freigabe**

---

## 0. Recherche-Zusammenfassung

### 0.1 Quellen

- Release Notes 2026.12 (`home-assistant.io/blog/2026/12/02/release-202612/`) und Changelog `core-2026.12`
- Der Entwickler-Blog und die Doku sind umgezogen: `developers.home-assistant.io` leitet jetzt auf
  **`contributors.home-assistant.io`** weiter.
- Contributor-Doku: Manifest, Quality Scale, Kategorien, Connectivity, AI Task, LLM API, Triggers & Conditions,
  Calendar-/Todo-Entity, Marketplace-Guide und Marketplace-Validierung
- Core-Quellcode `2026.12.0` (`pyproject.toml`, `components/timer_list/*`, `components/ai_task/task.py`,
  `components/panel_custom`), weil es zu `timer_list` noch keine Entwickler-Doku gibt

### 0.2 Was das Projekt betrifft

| Thema | Ergebnis | Folge für Gustl |
|---|---|---|
| **Python** | `requires-python = ">=3.14.2"` (Core 2026.12.0) | Entwicklung, CI und mypy auf Python 3.14 |
| **Marketplace** | HACS ist seit 2026.11 als **Marketplace** in HA eingebaut. Seit 01.12.2026 nimmt Core keine neuen Integrationen mehr an. | Veröffentlichung nur über den Marketplace. Aufbau wie bei HACS: `hacs.json` und `README.md` im Repo-Root, eine Integration unter `custom_components/gustl/`, GitHub-Releases |
| **Validierung** | `hacs/action@main` (`category: integration`) **und** `home-assistant/actions/hassfest@master`. Beide müssen grün sein. | Zwei Workflows: `validate.yaml` und `hassfest.yaml` |
| **Manifest** | Für Custom-Integrationen Pflicht: `domain`, `name`, `version`, `codeowners`, `documentation`, `issue_tracker`, `iot_class`. Neu sind `categories` (1–3, Format `kat.subkat`) und `connectivity`. Die HACS-Action bricht bei unbekannten Werten ab. | siehe §1.1 |
| **Kategorien** | Es gibt keine Kategorie „Küche/Rezepte“. Am besten passen `productivity_information.shopping_groceries`, `productivity_information.calendars_todos` und `appliances_cleaning.cooking` (laut Doku „Cooking and kitchen appliances“, für Gustl also nur bedingt passend). | Vorschlag in §1.1, **Frage 1** |
| **Connectivity** | Der Key ist optional. Es gibt keinen Wert für „rein lokal/berechnet“. Core lässt ihn für berechnende Integrationen weg. | Key weglassen |
| **Brands** | Custom-Integrationen liefern ihre Bilder seit 2026.3 im Ordner `custom_components/gustl/brand/` mit (`icon.png` 256², `icon@2x.png` 512², optional Logo und Dark-Varianten). Das Repo `home-assistant/brands` wird **nicht** gebraucht. | Ordner `brand/` |
| **Übersetzungen** | Für Custom-Integrationen kein `strings.json`. Fertige `translations/en.json` wird mitgeliefert, kein Lokalise. | Wir pflegen `translations/de.json` und `translations/en.json` von Hand |
| **README** | Abschnitte zwischen `<!-- ha-marketplace:exclude-start/end -->` erscheinen nicht im Marketplace (ab 2026.12) | Entwickler-Abschnitte so markieren |
| **Quality Scale** | Bronze hat 20 Regeln, Silber 10 weitere, darunter `test-coverage` > 95 % pro Modul, `reauthentication-flow`, `entity-unavailable`, `log-when-unavailable`, `parallel-updates`, `action-exceptions`, `config-entry-unloading`, `integration-owner`. Der Stand steht in `quality_scale.yaml`, hassfest prüft ihn. | Silber ist realistisch. `reauthentication-flow` wird als *exempt* begründet (keine Zugangsdaten). |
| **AI Task** | Python-Helper `ai_task.async_generate_data(hass, *, task_name, entity_id=None, instructions, structure: probatio.Schema \| None, attachments: list[dict] \| None, llm_api=None, context=None) -> GenDataTaskResult(conversation_id, data)`. Ohne `entity_id` wird die bevorzugte AI-Task-Entität genommen. Anhänge kommen als `{media_content_id, media_content_type}` aus Media Source. LiteLLM kann AI Task seit 2026.12. | Alle KI-Aufrufe laufen über diesen Helper. Fotos legen wir lokal ab und hängen sie per `media-source://` an. |
| **Validierung (Schemas)** | Seit Core 2026.9 ist **probatio** die Validierungs-Engine statt voluptuous. `structure` ist ein `probatio.Schema`. | Schemas für AI Task, Services und LLM-Tools mit probatio schreiben, sofern Core es so erwartet. Details klären wir im MVP am Code. |
| **LLM API** | `llm.Tool` mit `name`, `title`, `description`, `integration` (sonst Warnung, ab 2027.10 Fehler), `parameters`, `annotations=llm.ToolAnnotations(read_only, destructive, idempotent, open_world)`. `async_call` gibt **`llm.ToolResult(data=…)`** zurück, Plain-Dicts sind deprecated. **Tool-Namen müssen mit `gustl__` beginnen**, sonst funktionieren sie ab 2027.3 nicht mehr. Zwei Wege: eine eigene API über `llm.async_register_api(hass, API)` oder eine **`llm.py`-Plattform mit `async_get_tools(hass, llm_context, api_id)`**, die Tools zu den eingebauten APIs (`assist`, `homeassistant`) beisteuert. | Tools heißen z. B. `gustl__search_recipes`. Zum Weg siehe **Frage 2**. |
| **AI Tools / MCP** | Der MCP-Server liefert die Tool-Sets der LLM-APIs (Device control und admin-only „Home Assistant“). Seit 2026.12 gibt es Suche im MCP, Automations-/Trace-Tools und Repairs-Tools. | Tools, die wir zur `assist`-API beisteuern, sind automatisch auch über MCP erreichbar |
| **Conversation** | Conversation-Agenten, die keine Entitäten sind, sind deprecated | Betrifft uns nicht: Gustl bringt keinen eigenen Agenten mit |
| **`timer_list`** | **Baustein-Integration (neu in 2026.12)**: andere Integrationen liefern die Entitäten. API: `TimerListEntity` und eine fertige `InMemoryTimerListEntity` (Timer nur im Speicher, gehen bei Reload/Neustart verloren). Features: `CREATE_TIMER`, `PAUSE_TIMER`, `CANCEL_TIMER`, `ADD_TIME`, `REMOVE_TIMER`, `FINISH_TIMER`. Actions: `timer_list.create_timer`/`get_timers` (beide mit Antwort), `pause_timer`, `unpause_timer`, `cancel_timer`, `finish_timer`, `add_time`, `subtract_time`, `remove_timer`. Trigger: `timer_list.timer_created/finished/paused/unpaused/cancelled/time_changed`. Frontend: Timer-List-Karte und More-Info-Dialog. | Gustl liefert eine eigene `timer_list.gustl_kochtimer` als Unterklasse von `InMemoryTimerListEntity`. Siehe Widerspruch W3. |
| **Health-Ansicht** | Pro Config-Entry: läuft der Eintrag (und wenn nicht, warum), wie viele Entitäten verfügbar sind, offene Repairs, letzte Fehler und Warnungen im Log, Setup-Dauer | Saubere `ConfigEntryNotReady`/`ConfigEntryError`, `available` korrekt setzen, Logging nur bei Zustandswechsel |
| **Repairs** | `ir.async_create_issue(..., config_entry_id=…)` (seit 2026.11, das Issue verschwindet mit dem Entry). Neu: `config_subentry_id` (2026.12), `ir.async_refresh_issues(...)` als `with`-Block, das veraltete Issues automatisch entfernt. | Repairs werden immer an den Entry gebunden und gesammelt aktualisiert |
| **Triggers/Conditions** | Purpose-specific Triggers sind „graduated from Labs“. Plattformen `trigger.py` (`async_get_triggers`) und `condition.py` (`async_get_conditions`), Beschreibung in `triggers.yaml`/`conditions.yaml`, Icons in `icons.json`. Die Doku nennt die API „young, still changes often“. Device-Trigger nehmen keine neuen Implementierungen mehr an. | Eigene Trigger lohnen sich, aber erst in Phase 5 und gekapselt (siehe §6) |
| **Data Entry Flow** | Ein Step-Typ als Plain-String wirft jetzt `TypeError` | Immer `FlowResultType` verwenden |
| **Frontend** | Entfernt wurden `ha-list`, `ha-list-item` und alle `mwc-*`. Ersatz: `ha-list-base`, `ha-list-item-base`/`-button`, `ha-list-selectable`. `ha-*`-Elemente können sich in jedem Release ändern, nur `ha-card` ist praktisch stabil. Neu ist ein experimentelles Paket `@home-assistant/components`. | Das Panel nutzt nur wenige `ha-*`-Elemente (`ha-card`, Icons, Formulare) und sonst eigene Lit-Komponenten mit HA-CSS-Variablen |
| **Panel** | `panel_custom.async_register_panel(hass, frontend_url_path, webcomponent_name, sidebar_title, sidebar_icon, module_url, …, require_admin, config)` | Das Panel bündeln wir als ES-Modul und liefern es per Static Path aus |
| **Küchengeräte** | Electrolux ist neu (Ofen, Kochfeld, Haube …). Overkiz-Öfen haben jetzt Start/Stop-Switch, Endzeit-Sensor und „Temperatur erreicht“. Home Connect hat einen Programm-Laufzeit-Sensor und einen Reconfigure-Flow. Miele nur Kleinkram. VeSync-Heißluftfritteusen sind steuerbar. | Jede Integration bildet Öfen anders ab, deshalb arbeiten wir über ein Mapping auf vorhandene Entitäten (§2.6) und haben keine harte Abhängigkeit |

### 0.3 Widersprüche zwischen Prompt und Docs

- **W1 – Repo-Name:** Laut Prompt heißt das Repo `ha-gustl`, das GitHub-Repo heißt aber `kianhelmrich12/gustl`. Für den
  Marketplace spielt der Name keine Rolle (es zählt die Domain `gustl`). Umbenennen kannst du nur auf GitHub selbst.
- **W2 – „Health-Ansicht“** ist ein Dialog pro Config-Entry (Drei-Punkte-Menü), keine eigene API. Wir müssen nichts
  registrieren, nur sauber arbeiten.
- **W3 – `timer_list` per Sprachbefehl:** Die eingebauten Sprach-Timer („Stell einen Timer auf 9 Minuten“) landen
  in der `timer_list` des **Sprachsatelliten** (ESPHome/Assist-Satellit), nicht in einer Gustl-Entität. Intent-Namen
  für `timer_list` haben wir in der Doku nicht gefunden. Sprachsteuerung der Gustl-Kochtimer läuft deshalb über unsere
  LLM-Tools (`gustl__start_timer`, `gustl__next_step` …), also nur mit LLM-Agent. Mit dem eingebauten Agenten
  (ohne LLM) ginge das nur über eigene Sentences/Intents (optional, Phase 4). Außerdem sind die Timer der
  `InMemoryTimerListEntity` **nicht neustartfest**. Für Kochtimer halte ich das für akzeptabel.
- **W4 – „AI-Task-Entität *bzw.* Conversation-Agent“ in den Optionen:** Für Generierungen braucht Gustl nur die
  AI-Task-Entität (optional, sonst die bevorzugte aus den HA-Einstellungen). Die LLM-Tools nutzt jeder Agent, bei dem
  die passende LLM-API aktiviert ist. Eine Auswahl des Conversation-Agenten in Gustl ist deshalb überflüssig. Ich
  lasse sie weg, wenn du nichts anderes willst.
- **W5 – Kategorie:** Es gibt keine Kategorie „Rezepte/Küche“, siehe Frage 1.
- **W6 – Übersetzungen:** Kein `strings.json` und kein Lokalise für Custom-Integrationen. Wir pflegen `de.json` und
  `en.json` direkt.
- **W8 – Test-Paket:** Der Prompt nennt `pytest-homeassistant-custom-component`. Dessen letzte Version (0.13.375) ist an HA 2026.10.4
  gebunden und lädt mit 2026.12 nicht (u. a. `httpx`→`httpx2`-Alias, geänderte Logger-API). Core liefert seit 2026.12 selbst
  `pytest-homeassistant` für Custom-Integrationen aus; das ist laut README der Nachfolger.
- **W7 – Bronze-Regel `brands`** spricht vom Brands-Repository. Für Custom-Integrationen gilt stattdessen der Ordner
  `brand/` (und die HACS-Action akzeptiert beides).

---

## 1. Rahmen

### 1.1 Manifest (Entwurf)

```json
{
  "domain": "gustl",
  "name": "Gustl",
  "after_dependencies": ["ai_task", "conversation"],
  "categories": [
    "productivity_information.shopping_groceries",
    "productivity_information.calendars_todos",
    "appliances_cleaning.cooking"
  ],
  "codeowners": ["@KianHelmrich12"],
  "config_flow": true,
  "dependencies": ["frontend", "http", "media_source", "panel_custom", "timer_list"],
  "documentation": "https://github.com/KianHelmrich12/gustl",
  "integration_type": "service",
  "iot_class": "calculated",
  "issue_tracker": "https://github.com/KianHelmrich12/gustl/issues",
  "quality_scale": "silver",
  "requirements": [],
  "single_config_entry": true,
  "version": "0.1.0"
}
```

- `single_config_entry`: ein Eintrag pro Haushalt. Mehrere Haushalte pro HA-Instanz halte ich für unnötig.
- `iot_class: calculated`: Gustl rechnet lokal. Der URL-Import ist ein einzelner Abruf auf Anfrage, kein Polling.
- `requirements: []`: Den JSON-LD-Parser und die Einheiten-Normalisierung schreiben wir selbst (stdlib `html.parser`
  und `json`). Das hält die Abhängigkeiten klein (`dependency-transparency`). `recipe-scrapers` wäre eine Alternative,
  arbeitet aber synchron und bringt viele Abhängigkeiten mit.
- `hacs.json`: `{"name": "Gustl", "homeassistant": "2026.12.0"}`

### 1.2 Persistenz: `helpers.storage.Store` (Begründung)

**Entscheidung: `Store` (JSON unter `.storage/`), aufgeteilt in mehrere Dateien, Bilder im Media-Ordner.**

- Das ist der HA-übliche Weg: async, atomisches Schreiben, `async_delay_save` bündelt Schreibvorgänge, und Daten
  landen automatisch im HA-Backup.
- Versionierte Migrationen gibt es eingebaut (`version`/`minor_version` und `_async_migrate_func`).
- Mengengerüst: Ein Haushalt hat realistisch einige hundert bis wenige tausend Rezepte, also wenige MB JSON. Suchen
  und Filtern im Speicher geht schnell genug.
- SQLite bräuchte eine Executor-Kapselung oder `aiosqlite` (zusätzliche Abhängigkeit), eigene Migrationen und ist für
  Diagnostics/Backup unpraktischer. Der Vorteil (Abfragen) wiegt das bei dieser Datenmenge nicht auf.
- Damit nicht bei jeder Änderung alles neu geschrieben wird, teilen wir in mehrere Stores auf:
  `gustl.recipes`, `gustl.plan`, `gustl.pantry`, `gustl.shopping`, `gustl.settings` (z. B. Tag-Liste, Gang-Reihenfolge).
- Bilder liegen unter `<media_dir local>/gustl/recipes/<recipe_id>/…` und werden über
  `media-source://media_source/local/gustl/...` angesprochen. Für den Foto-Import nutzen wir die
  Upload-Funktion von Media Source.

Wenn die Datenmenge später doch stört, kapselt ein `Repository`-Interface die Persistenz. Ein Wechsel auf SQLite ändert
dann nur diese Schicht.

---

## 2. Datenmodell

Als `dataclass(slots=True, kw_only=True)` in `models.py`, mit `to_dict`/`from_dict` für Store und Websocket.

```text
Recipe
  id: str (ULID)            name: str              description: str | None
  servings: float           yield_text: str | None  (z. B. "1 Blech")
  prep_minutes / cook_minutes / total_minutes: int | None
  ingredients: list[IngredientLine]
  steps: list[Step]
  tags: list[str]           cuisine: str | None    course: str | None
  diets: set[Diet]          (vegetarian, vegan, pescetarian, gluten_free, lactose_free …; teils abgeleitet)
  images: list[str]         (media-source IDs, erstes = Titelbild)
  source: Source | None     (url, name, imported_from: url|photo|text|mealie|tandoor|manual)
  rating: int | None        notes: str | None      nutrition: dict | None
  created_at / updated_at / last_cooked_at: datetime

IngredientLine
  id: str                   group: str | None      (z. B. "Für den Teig")
  quantity: float | None    quantity_max: float | None   (Bereiche "2–3")
  unit: Unit | None         (normalisiert, metrisch; Original in raw)
  food: str                 food_key: str          (normalisierter Schlüssel, z. B. "mehl_weizen_405")
  note: str | None          optional: bool         raw: str

Step
  id: str   text: str   duration_s: int | None   temperature_c: int | None
  timer_label: str | None   ingredient_ids: list[str]   appliance_mode: str | None (z. B. "umluft")

MealSlot (Einstellungen)   key, label{de,en}, default_time, enabled, order
MealPlanEntry
  uid: str   date: date   slot: str   recipe_id: str | None   title: str (Freitext/Fallback)
  servings: float   leftovers_from: str | None  (uid des Eintrags, dessen Reste gegessen werden)
  cook_double: bool   note: str | None   status: planned|cooked|skipped

ShoppingItem
  uid   food_key   display: str ("500 g Mehl")   quantity/unit   aisle: Aisle
  sources: list[{plan_uid, recipe_id}]   manual: bool   status: needs_action|completed

PantryItem
  id   food_key   name   quantity/unit   location: pantry|fridge|freezer
  best_before: date | None   opened_at: date | None   added_at

CookingSession (nur Laufzeit, wird für Wiederaufnahme im Store gespiegelt)
  recipe_id   servings   step_index   started_at   timer_ids: dict[step_id, timer_id]

HouseholdSettings (Options Flow)
  household_size, diet, exclusions/intolerances, dislikes, likes,
  ai_task_entity_id | None, slots, language (de|en), no_repeat_days,
  weekday_time_budget_min / weekend_time_budget_min, busy_calendars: list[entity_id],
  pantry_auto_consume: bool, expiry_warning_days, aisle_order, appliance_mapping
```

**Einheiten:** Eigene Tabelle mit Basiseinheiten g, ml und Stück plus Küchenmaßen (EL, TL, Prise, Bund, Dose,
Packung, cup, tbsp, oz, lb …) und Synonymen auf Deutsch und Englisch. Umrechnung Volumen ↔ Gewicht nur, wenn für die
Zutat eine Dichte bekannt ist (kleine Tabelle, z. B. Mehl, Zucker, Butter). Sonst bleibt die Einheit erhalten.
**Gangfolge im Supermarkt:** Enum `Aisle` (Obst & Gemüse, Brot, Kühlregal, Fleisch/Fisch, Tiefkühl, Trockenwaren,
Gewürze, Getränke, Drogerie, Sonstiges). Die Zuordnung zur Zutat kommt aus Regeln, optional ergänzt per AI Task und
dann gecacht pro `food_key`.

---

## 3. Entitäten (ein Service-Device „Gustl“)

| Entität | Plattform | Inhalt |
|---|---|---|
| `calendar.gustl_essensplan` | calendar | Einträge des Wochenplans. `CREATE_EVENT`, `UPDATE_EVENT` und `DELETE_EVENT` werden auf `MealPlanEntry` abgebildet. Start = Slot-Uhrzeit, Titel = Gericht, Beschreibung = Portionen, Link, Reste-Hinweis. |
| `todo.gustl_einkaufsliste` | todo | Create/Update/Delete/Move und `SET_DESCRIPTION_ON_ITEM`. Die Beschreibung zeigt Gang und Herkunft. |
| `todo.gustl_vorrat_speisekammer` / `_kuehlschrank` / `_gefrierschrank` | todo | Vorrat pro Ort. **MHD = `due`** (`SET_DUE_DATE_ON_ITEM`). Abhaken = verbraucht. |
| `sensor.gustl_naechste_mahlzeit` | sensor | Name des nächsten Gerichts, Attribute: Slot, Zeit, Rezept-ID |
| `sensor.gustl_vorrat_laeuft_ab` | sensor | Anzahl der Artikel innerhalb von `expiry_warning_days`, Attribut: Liste |
| `sensor.gustl_kochmodus` | sensor (enum) | `idle` / `cooking`, Attribute: Rezept, Schritt n/N, Schritttext |
| `timer_list.gustl_kochtimer` | timer_list | Unterklasse von `InMemoryTimerListEntity` für parallele Kochtimer |

Den Kochmodus bilde ich bewusst als Sensor ab und nicht als `select`/`number`: Bedient wird er über Actions, Tools
und das Panel. Alle Entitäten setzen `has_entity_name`, `unique_id` und `translation_key`.

**Events:** `gustl_cooking_started`, `gustl_cooking_step_changed`, `gustl_cooking_finished`, `gustl_plan_updated`,
`gustl_shopping_list_generated`.

---

## 4. Services / Actions

Alle mit `SupportsResponse.OPTIONAL` oder `ONLY` und mit Schema. Fehler werfen `ServiceValidationError` bzw.
`HomeAssistantError` mit `translation_key`.

| Action | Zweck | Antwort |
|---|---|---|
| `gustl.import_recipe` | `url` \| `image` (Media-ID) \| `text` \| `file` (Mealie/Tandoor-JSON), `save` (bool) | Rezept(e) |
| `gustl.create_recipe` / `update_recipe` / `delete_recipe` | CRUD | Rezept |
| `gustl.search_recipes` | Text, Zutaten, Tags, max. Zeit, Ernährungsform | Trefferliste |
| `gustl.scale_recipe` | `recipe_id`, `servings` | skalierte Zutaten |
| `gustl.generate_plan` | `start`, `days`, `slots`, Zusatzwünsche, `dry_run` | Planvorschlag (und Übernahme, wenn nicht `dry_run`) |
| `gustl.set_meal` / `clear_meal` | einen Slot setzen oder leeren | Eintrag |
| `gustl.generate_shopping_list` | Zeitraum, `subtract_pantry`, `replace`/`merge` | Liste |
| `gustl.start_cooking` / `next_step` / `previous_step` / `stop_cooking` | Kochmodus | Session-Status |
| `gustl.consume_pantry` | nach dem Kochen abbuchen (auch automatisch, wenn aktiviert) | Änderungen |
| `gustl.preheat_appliance` | Ofen auf Rezepttemperatur vorheizen (über das Mapping) | ausgeführte Aktion |

Das Panel nutzt zusätzlich eine **Websocket-API** (`gustl/recipes/list|get|save|delete`, `gustl/plan/get|move`,
`gustl/cooking/subscribe` …). Sie ist für die UI schneller als Service-Aufrufe und kann Abos.

---

## 5. KI-Integration

### 5.1 AI Task (alle Generierungen)

Zentral in `ai.py` als `GustlAI` mit Methoden wie `extract_recipe_from_text`, `extract_recipe_from_image`,
`suggest_plan`, `suggest_meals(ingredients)` und `classify_aisles`. Jede Methode:

1. baut `instructions` aus Templates (Deutsch/Englisch je nach Option, Haushaltsprofil wird eingefügt),
2. ruft `ai_task.async_generate_data(..., entity_id=options.ai_task_entity_id, structure=<probatio-Schema>)` auf,
3. validiert und normalisiert die Antwort in eigene Dataclasses. Ungültige Antworten führen zu einem
   `HomeAssistantError` mit Übersetzung, nicht zum Absturz.

Fehlt eine nutzbare AI-Task-Entität, legen wir ein Repair-Issue `no_ai_task_entity` an (an den Entry gebunden).
Alles außer den KI-Funktionen läuft dann weiter.

**Planung:** Gustl filtert vorher deterministisch: Ausschlüsse, keine Wiederholung innerhalb von X Tagen,
Zeitbudget pro Tag, Vorräte mit kurzem MHD bevorzugt. Das LLM bekommt nur eine **Kandidatenliste** (IDs, Titel,
Dauer, Tags, Hauptzutaten) und gibt `[{date, slot, recipe_id | new_idea, servings, cook_double}]` zurück. Die
Antwort wird gegen die Regeln geprüft. Das Zeitbudget pro Tag ergibt sich aus den gewählten Kalendern
(`calendar.get_events`, freie Zeit vor dem Abend-Slot), mit den Optionswerten als Obergrenze.

**Datenschutz:** Unverträglichkeiten und Ausschlüsse liegen nur im Config-Entry bzw. Store. Sie gehen nur dann im
Prompt an das LLM, wenn sie für die Aufgabe nötig sind (Planung, Vorschläge). Den Hinweis dazu zeigt der Options Flow.

### 5.2 LLM-Tools (Assist / MCP)

| Tool | read_only | Beschreibung |
|---|---|---|
| `gustl__search_recipes` | ✓ | Suche nach Text, Zutaten, Tags, Zeit |
| `gustl__get_meal_plan` | ✓ | Plan für einen Tag oder Zeitraum („Was gibt's heute?“) |
| `gustl__suggest_meal` | ✓ | Vorschläge aus vorhandenen Zutaten oder Wünschen (Rezepte aus der Sammlung, sonst Idee) |
| `gustl__get_pantry` | ✓ | Vorrat, optional nur bald ablaufende Artikel |
| `gustl__add_to_shopping_list` | ✗ | Artikel hinzufügen („Setz Milch auf die Einkaufsliste“) |
| `gustl__plan_meals` | ✗ | Planung mit Vorgaben („vegetarisch, max. 30 min unter der Woche“) |
| `gustl__start_cooking` / `gustl__next_step` / `gustl__previous_step` | ✗ | Kochmodus |
| `gustl__get_cooking_step` | ✓ | aktueller Schritt, „Wie viel Mehl?“ (Mengen skaliert) |
| `gustl__start_timer` | ✗ | Kochtimer in `timer_list.gustl_kochtimer` |
| `gustl__scale_recipe` | ✓ | Portionen umrechnen |

Gegenüber deiner Liste sind `plan_meals`, `get_cooking_step`, `previous_step` und `start_timer` dazugekommen, weil
sonst die Beispielsätze nicht abgedeckt sind. Alle Tools geben `llm.ToolResult` zurück und setzen
`integration = DOMAIN`, `title` und `annotations`.

---

## 6. Purpose-specific Triggers & Conditions (Prüfung)

Sinnvoll, aber die API ist laut Doku „young, still changes often“. Vorschlag: **Phase 5**, gekapselt in
`trigger.py`/`condition.py`, mit Tests, damit Änderungen an der API nur diese Dateien betreffen.

- Trigger `gustl.meal_starts_soon` (Optionen: Slot, Vorlauf in Minuten), z. B. um rechtzeitig vorzuheizen oder
  aufzutauen
- Trigger `gustl.pantry_item_expiring` (Vorlauf in Tagen, Ort)
- Trigger `gustl.cooking_started` / `gustl.cooking_finished` (als nutzerfreundliche Alternative zu den Events)
- Condition `gustl.is_cooking`, `gustl.meal_planned` (Slot, Tag)

Bis dahin decken Events und Sensoren dieselben Fälle ab.

## 7. Küchengeräte (optional, keine harte Abhängigkeit)

Im Options Flow (Schritt „Geräte“) wählt man pro Gerät Entitäten aus (Entity-Selector, gefiltert nach Domain). Eine
kleine Profil-Tabelle übersetzt die Absicht „vorheizen auf X °C, Modus Umluft“ in Service-Aufrufe:

- **generic**: `number.set_value` (Solltemperatur) und `select.select_option` (Programm), dann `switch.turn_on` /
  `button.press` (Start)
- Profile für **Home Connect**, **Miele**, **Electrolux** und **Overkiz** setzen nur Voreinstellungen für dieses
  Mapping. Sie importieren keinen Code dieser Integrationen.

Ein Rezeptschritt mit `temperature_c` bietet im Kochmodus „Ofen vorheizen“ an. Ist die gemappte Entität
`unavailable`, kommt eine verständliche Fehlermeldung, aber kein Repair-Issue.

---

## 8. Ordnerstruktur

```text
.
├── custom_components/gustl/
│   ├── __init__.py            # Setup/Unload, runtime_data, Services, WS, Panel
│   ├── manifest.json  quality_scale.yaml  services.yaml  icons.json
│   ├── const.py  models.py  storage.py      # Dataclasses + Store-Repositories
│   ├── coordinator.py         # GustlData: Zustand, Listener, Events
│   ├── config_flow.py         # Config + Options Flow
│   ├── recipes/               # parser_jsonld.py, ingredients.py, units.py, scaling.py, importers (mealie, tandoor), fetch.py
│   ├── planning.py  shopping.py  pantry.py  cooking.py  appliances.py
│   ├── ai.py                  # AI-Task-Wrapper + Schemas
│   ├── llm.py                 # LLM-Tools (Plattform bzw. eigene API)
│   ├── services.py  websocket_api.py  diagnostics.py  repairs.py
│   ├── calendar.py  todo.py  sensor.py  timer_list.py
│   ├── trigger.py  condition.py  triggers.yaml  conditions.yaml   # Phase 5
│   ├── frontend/              # gebaute Bundles (gustl-panel.js, gustl-cards.js)
│   ├── brand/icon.png  icon@2x.png  logo.png …
│   └── translations/de.json  en.json
├── frontend/                  # Lit + TypeScript-Quellcode, Vite/Rollup, eslint, tsc
├── tests/                     # pytest-homeassistant-custom-component, fixtures/jsonld/*.html|json
├── .devcontainer/  .github/workflows/{validate,hassfest,lint,tests,frontend,release}.yaml
├── scripts/{setup,develop,lint,test}   # OS-neutral, nutzen uv bzw. npm
├── config/configuration.yaml           # Dev-Instanz
├── pyproject.toml  hacs.json  README.md  LICENSE
```

Zur Toolchain: `uv` verwaltet Python 3.14 selbst, deshalb funktioniert das Setup auf Arch, im Devcontainer und in CI
gleich. Für Tests nutzen wir das seit Core 2026.12 offizielle Paket **`pytest-homeassistant`** (gleiche Version wie HA). `pytest-homeassistant-custom-component` gibt es nur bis HA 2026.10.4 und ist mit 2026.12 inkompatibel (siehe W8). Frontend mit
Node LTS. Der Devcontainer bringt Python 3.14 und Node mit, `scripts/develop` startet `hass -c config`.

## 9. Phasen (wie im Prompt)

1. ✅ Recherche + dieses Dokument → **dein OK**
2. MVP: Gerüst, Config/Options Flow, Store, Rezept-CRUD + URL-Import (JSON-LD), Kalender, Einkaufsliste,
   Grundtests, CI
3. KI: AI-Task-Planung, Text-/Foto-Import, LLM-Tools
4. Kochmodus + `timer_list`, Panel, Karten
5. Vorrat/MHD, Küchengeräte, Triggers/Conditions, Release (README, Screenshots, Brand)

## 10. Offene Fragen

1. **Kategorien:** Ist `["productivity_information.shopping_groceries", "productivity_information.calendars_todos",
   "appliances_cleaning.cooking"]` in Ordnung? Die erste ist die primäre Kategorie.
2. **LLM-Tools:** (a) über eine `llm.py`-Plattform zur eingebauten **Assist-API** beisteuern (jeder Agent mit
   „Assist“ und der MCP-Server sehen sie automatisch, abschaltbar in den Gustl-Optionen) **oder** (b) eine eigene API
   „Gustl“ registrieren, die man pro Agent zusätzlich auswählt. Meine Empfehlung ist (a) mit Opt-out.
3. **Frontend-Build:** Gebaute JS-Bundles ins Repo committen (CI prüft, dass sie aktuell sind) **oder** nur im
   Release-ZIP ausliefern (`zip_release`)? Meine Empfehlung: committen, das ist einfacher und funktioniert auch bei
   Installation vom Branch.
4. **Kochtimer neustartfest?** Für das MVP reicht `InMemoryTimerListEntity`. Persistenz wäre eine eigene Unterklasse
   von `TimerListEntity` mit Store.
5. **Lizenz:** MIT oder Apache-2.0?
6. **Arbeitsbranch:** Diese Umgebung schreibt den Branch `claude/modest-meitner-7kz5uj` vor, von dem aus ich Draft-PRs
   gegen `main` öffnen würde. Commit-Nachrichten und PR-Texte schreibe ich nach deiner Regel ohne KI-Verweise.

---

## 11. Stand der Umsetzung (0.2) und Abweichungen vom Vorschlag

Umgesetzt sind die Phasen 1–5 mit diesen Abweichungen:

| Vorschlag | Umsetzung | Grund |
|---|---|---|
| Vorrat pro Ort (Speisekammer, Kühlschrank, Gefrierschrank) | Eine Vorratsliste `todo.gustl_vorrat` mit MHD | Einfacher Einstieg; Orte lassen sich später als weitere Listen ergänzen. **Offen, ob gewünscht.** |
| Geräteprofile (Home Connect, Miele …) und `gustl.preheat_appliance` | Skript pro Kochschritt (Option „Küche“), Event `gustl_cooking_step` und Trigger `gustl.cooking_step` mit `temperature_c` | Ein Skript deckt jedes Gerät ab, ohne Profile pflegen zu müssen. **Offen, ob Profile trotzdem gewünscht sind.** |
| `gustl.scale_recipe` | `gustl.get_recipe` mit `servings` | Eine Action weniger, gleiche Funktion |
| `next_step` / `previous_step` / `stop_cooking` | `gustl.cooking_step` (`action`/`step`), `gustl.finish_cooking` (`cooked`) | Weniger Actions, auch „springe zu Schritt 3“ möglich |
| Websocket `gustl/recipes/…`, `gustl/plan/…`, `gustl/cooking/subscribe` | `gustl/overview`, `gustl/recipe`, `gustl/subscribe`; Änderungen laufen über die Actions | Panel, Automationen und Sprache verhalten sich gleich |
| Event `gustl_cooking_step_changed` | `gustl_cooking_step` | kürzer |
| Kochtimer neustartfest | `InMemoryTimerListEntity` | wie in Frage 4 für den Anfang vorgeschlagen |

`gustl.consume_pantry` bucht nur Einträge mit Menge in passender Einheit ab; nach dem Kochen geschieht das
automatisch, wenn die Option „Nach dem Kochen abbuchen“ an ist (Standard: aus).

Der Import von Mealie-/Tandoor-Exporten ist eine eigene Action `gustl.import_file` (statt `file` in
`gustl.import_recipe`), weil sie viele Rezepte auf einmal liefert. Sie liest `.zip` (auch verschachtelt, wie bei
Tandoor) und `.json` und erkennt das Format an den Feldern; erlaubt sind nur Pfade, die Home Assistant freigibt
(`www`, Medienordner, `allowlist_external_dirs`).

Releases: Ein Tag `vX.Y.Z` startet `.github/workflows/release.yaml` (Version prüfen, CI, hassfest, GitHub-Release
mit `gustl.zip`). Der Marketplace braucht veröffentlichte GitHub-Releases, ein Tag allein reicht nicht. `zip_release`
bleibt aus: Das Bundle ist committet, der Marketplace lädt den Ordner aus dem Release; das ZIP ist für die manuelle
Installation. Statt sechs einzelner Workflows gibt es `ci.yaml` (Lint, Typen, Tests, Frontend), `validate.yaml`
(Marketplace, hassfest) und `release.yaml`.
