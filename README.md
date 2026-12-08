# Gustl

Recipes, meal planning, shopping lists and cooking for Home Assistant – built on Home
Assistant's own building blocks (calendar, to-do, AI Task, Assist) instead of a separate app.

> **Status:** 0.3 – recipes, import (URL, text, photo),
> meal planning with or without AI, shopping list, pantry with best-before dates, cooking mode
> with timers, "what can I cook?" with AI ideas, a sidebar panel, dashboard cards and Assist tools.

![Week view of the Gustl panel](docs/images/panel-week.png)

Gustl speaks German and English.

## Features

- **Recipes** with ingredients (quantity, unit, food, note), steps (with times and
  temperatures detected from the text), servings, tags and source.
- **Import from a URL** via schema.org/Recipe (JSON-LD), as used by most recipe sites and blogs.
  Pages without it, plain text and **photos** (e.g. of a cookbook page) are read with AI Task.
- **Scaling** to any number of servings, metric units by default.
- **Meal plan** as a calendar entity: breakfast, lunch and dinner slots, free text or recipes,
  "cook double" and leftovers.
- **Meal planning** for the next days: respects diet, exclusions, dislikes, the time you have
  for cooking (also from your calendars) and variety. With AI Task the AI chooses among
  suitable recipes and takes wishes ("more fish"); without AI a rule-based planner fills the
  week. Every AI choice is checked again before it is saved.
- **Assist tools:** ask your voice assistant what's for dinner, what you can cook with what's in
  the fridge, to plan the week or to put milk on the shopping list.
- **Shopping list** as a to-do entity, generated from the plan: ingredients are merged, staples
  (salt, pepper, water) skipped, what is in the pantry subtracted and items sorted by
  supermarket aisle. Your own items stay.
- **Pantry** as a to-do entity with best-before dates. Checked-off shopping items move into it.
  Planning prefers recipes that use up what expires soon.
- **Cooking mode:** step by step on the panel, a dashboard card or by voice. Step times start
  kitchen timers on a `timer_list` entity; every step fires an event and can run a script, e.g.
  to preheat the oven.
- **"What can I cook?"** in the panel and as an action: recipes you can make with what is in
  the pantry (or what you name), new AI ideas for it, and one click to put what is missing on
  the shopping list, save an idea as a recipe or plan it for today.
- **Sidebar panel** with week view, recipe book (import, create, scale), "What can I cook?" with
  a chat to your voice assistant, the shopping list by aisle and cooking mode, plus three
  **dashboard cards**.

## Use cases

- **Plan the week on Sunday:** "Woche planen" in the panel (or `gustl.generate_plan` in an
  automation), adjust a few meals, then generate the shopping list.
- **Cook from a tablet in the kitchen:** start the meal from the week view; the cooking card on a
  wall dashboard shows the step and timers, "Nächster Schritt" works by voice.
- **Use up what you have:** keep the pantry up to date (checked-off shopping items move there);
  planning prefers recipes with ingredients that expire soon, and Assist answers "Was kann ich
  mit Zucchini und Feta kochen?".
- **Collect recipes:** share a recipe link, paste text or take a photo of a cookbook page.
- **Move from Mealie or Tandoor:** export there, copy the ZIP to `www/` and run
  `gustl.import_file`.

## Requirements

- Home Assistant **2026.12** or newer.

## Installation

### Marketplace (recommended)

<!-- ha-marketplace:exclude-start -->
[![Open Gustl in the Marketplace of your Home Assistant.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=KianHelmrich12&repository=gustl&category=integration)

1. Click the button above, or open **Settings → Marketplace → ⋮ → Add from link** and enter
   `https://github.com/KianHelmrich12/gustl` (type: integration).
<!-- ha-marketplace:exclude-end -->
2. Select **Gustl** and **Download**.
3. Restart Home Assistant when asked.
4. Continue with [Setup](#setup).

Updates appear under **Settings → Updates** with the release notes.

<!-- ha-marketplace:exclude-start -->
### Manual

1. Download `gustl.zip` from the [latest release](https://github.com/KianHelmrich12/gustl/releases/latest).
2. Extract it into a new folder `custom_components/gustl` in your Home Assistant configuration
   folder (next to `configuration.yaml`), so that `custom_components/gustl/manifest.json` exists.
3. Restart Home Assistant and continue with [Setup](#setup).
<!-- ha-marketplace:exclude-end -->

## Setup

[![Open your Home Assistant instance and start setting up Gustl.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=gustl)

Go to **Settings → Devices & services → Add integration → Gustl** and answer four questions:

| Field | Meaning |
|---|---|
| People in the household | Default servings for planning and shopping. |
| Language | Language of the shopping list, quantities and AI texts (German or English). |
| Diet | Omnivore, flexitarian, pescetarian, vegetarian or vegan. |
| Planned meals | Which meals of the day are planned. |

Gustl can be set up once per Home Assistant instance.

## Options

**Settings → Devices & services → Gustl → Configure**:

- **Household:** people, language, diet, exclusions and intolerances, dislikes.
  Recipes with excluded ingredients are filtered out before the AI sees them; the list itself is
  not sent to the AI.
- **Planning:** planned meals and their times, length of a meal in the calendar, days before a
  dish may repeat, maximum cooking time on weekdays and weekends, and calendars with your
  appointments: an appointment shortly before a meal shortens the cooking time, one during the
  meal leaves leftovers or a free slot.
- **Kitchen:** a script that runs at every cooking step (see below), whether checked-off
  shopping items move into the pantry, whether cooked recipes are taken out of the pantry, and
  how many days ahead "expiring soon" looks.
- **AI and Assist:** AI task entity used for AI features (empty = the preferred one from the
  Home Assistant settings) and whether Gustl offers its tools to Assist.

Changing options reloads the integration; your data is kept.

## Entities

| Entity | Description |
|---|---|
| `calendar.gustl_meal_plan` (`calendar.gustl_essensplan` in German) | The meal plan. Every planned meal is an event. Create, move and delete meals in the calendar; a meal whose title matches a recipe name is linked to that recipe. |
| `todo.gustl_shopping_list` (`todo.gustl_einkaufsliste`) | The shopping list. Items you add are parsed ("2 l Milch") and sorted into an aisle. |
| `todo.gustl_pantry` (`todo.gustl_vorrat`) | What you have at home, with an optional best-before date (due date). |
| `timer_list.gustl_cooking_timers` (`timer_list.gustl_kochtimer`) | Kitchen timers of the cooking mode. Timers are kept in memory and do not survive a restart. |
| `sensor.gustl_cooking_mode` (`sensor.gustl_kochmodus`) | `idle` or `cooking`; attributes: recipe, step, total steps, step text, duration and temperature. |
| `sensor.gustl_next_meal` (`sensor.gustl_nachste_mahlzeit`) | Title of the next planned meal; attributes: date, slot, recipe. |
| `sensor.gustl_expiring_soon` (`sensor.gustl_bald_ablaufend`) | Number of pantry items that expire within the configured days; attribute `items`. |

## Panel and cards

Gustl adds a **Gustl** entry to the sidebar:

- **Week:** the plan of a week. Add a recipe or free text to a slot, remove meals, start cooking,
  plan the week (with wishes) and generate the shopping list. Pantry items that expire soon are
  shown on top.
- **Recipes:** search, import from a URL or text, create recipes, scale servings, delete.
- **What can I cook?:** a chat with your voice assistant (Assist) and suggestions: enter what you
  have (or leave it empty to use the pantry) and wishes. You get matching recipes with what is
  missing and – with AI Task – new ideas. Buttons put the missing ingredients on the shopping
  list, plan a recipe for today or save an idea as a recipe.
- **Shopping:** the shopping list grouped by supermarket aisle; add items, check them off,
  remove checked items.
- **Cooking:** the current step in large type, back/next, a timer button for steps with a
  time, running timers with pause and cancel, the ingredients for the chosen servings.

Getting started and phones:

- Empty tabs say what to do next and offer it as one tap: add or import a recipe, get ideas,
  plan the week, or fill an empty shopping list from the meals of the next 7 days.
- Today is marked in the week. Tapping "+" on a slot opens one field: type to search your
  recipes, or keep the text as a free-text meal – Enter takes the only match or the text.
- **What can I cook?** shows example questions you can tap ("What can I cook today?", "What is
  missing for tomorrow?", …). The microphone button opens Home Assistant's own voice assistant:
  the native Assist screen in the Companion app, otherwise the Assist dialog of the browser
  once Home Assistant has loaded it (for example after using Assist on a dashboard).
- On narrow screens the tabs show icon and label; on touch screens all buttons are at least
  44 px. Icon buttons have labels for screen readers.

| | |
|---|---|
| ![Recipe](docs/images/panel-recipe.png) | ![Cooking mode](docs/images/panel-cooking.png) |
| ![What can I cook?](docs/images/panel-ask.png) | ![Shopping list](docs/images/panel-shopping.png) |

Three cards can be added to any dashboard (they appear in the card picker):

```yaml
type: custom:gustl-meal-plan-card
days: 3          # 1–14, default 3
title: Essen     # optional
```

```yaml
type: custom:gustl-cooking-card
```

```yaml
type: custom:gustl-ask-card   # "What can I cook?" for a kitchen tablet
chat: true       # show the chat with Assist, default true
title: Kochen    # optional
```

![Cards](docs/images/cards.png)

## Actions

All actions are under the `gustl` domain. Most return data (`response_variable`).

| Action | What it does |
|---|---|
| `gustl.import_recipe` | Import a recipe from a `url`, a `text` or an `image` (photo). Pages without schema.org/Recipe, text and photos need AI Task (without it, a text with the name on the first line and the sections "Zutaten:"/"Ingredients:" and "Zubereitung:"/"Instructions:" is still read); photos need an AI task entity that supports attachments. Importing the same URL again returns the stored recipe unless `update_existing: true`. |
| `gustl.import_file` | Import all recipes of a **Mealie** or **Tandoor** export (`.zip`) or of a `.json` file (Mealie, Tandoor or schema.org). `path` is relative to the configuration folder, e.g. `www/mealie.zip`; allowed are `www`, the media folders and folders in `allowlist_external_dirs`. Recipes with the same source or name are skipped unless `update_existing: true`. Returns the created, updated and skipped recipes. |
| `gustl.create_recipe` / `gustl.update_recipe` / `gustl.delete_recipe` | Manage recipes. Ingredients are lines like `200 g Mehl`, steps are plain text. |
| `gustl.get_recipe` | Return a recipe, scaled to `servings` if given. |
| `gustl.search_recipes` | Search by text, ingredients, tags and maximum time. |
| `gustl.set_meal` / `gustl.clear_meal` | Plan or remove a meal (`date`, `slot`, `recipe_id` or `title`). `leftovers: true` plans the leftovers of an earlier meal with the same recipe and makes that one "cook double". |
| `gustl.get_meal_plan` | Return the planned meals of a period (default: the next 7 days). |
| `gustl.generate_plan` | Plan the free meals of `days` days from `start_date` (default: 7 days from today). Optional: `slots`, `wishes`, `overwrite` (also replan planned meals), `dry_run` (return without saving), `use_ai` (default: AI if set up, falling back to the rule-based planner; `false`: never). Returns the meals and the slots that could not be filled. |
| `gustl.generate_shopping_list` | Build the shopping list from the plan (default: the next 7 days). Generated items are replaced, your own items stay; pantry items are subtracted. |
| `gustl.start_cooking` | Start cooking mode with `recipe_id`, with the meal at `date`/`slot`, or with the next planned meal. Optional `servings` (default: from the plan, doubled for "cook double"). |
| `gustl.cooking_step` | Go to the `next`, `previous`, `first` or `last` step (`action`) or to step number `step`. |
| `gustl.start_cooking_timer` | Start a timer for the current step (or step number `step`) with the time from its text. |
| `gustl.consume_pantry` | Take the ingredients of `recipe_id` (for `servings`, default: household size) out of the pantry. Only items with a quantity in a matching unit are reduced, items that reach zero are removed, the earliest best-before date goes first. `dry_run: true` only returns the changes. |
| `gustl.suggest_meals` | "What can I cook?": recipes that use the food at hand (`ingredients`, default: the pantry), with what is missing, plus up to `ideas` (0–5, default 3) new AI ideas. Optional `wishes`, `max_minutes`, `use_ai`. Only returns data. |
| `gustl.add_to_shopping_list` | Put `items` and/or the ingredients of `recipe_id` (for `servings`) on the shopping list. With `only_missing` (default) staples and food at hand are left out: the pantry, or the `ingredients` you name. |
| `gustl.finish_cooking` | End cooking mode. With `cooked: true` (default) the recipe is marked as cooked and the meal as done, and – if enabled in the options – its ingredients are taken out of the pantry. |

Example: import a recipe and plan it for tomorrow.

```yaml
actions:
  - action: gustl.import_recipe
    data:
      url: https://www.example.com/rezepte/linsen-dal
    response_variable: imported
  - action: gustl.set_meal
    data:
      date: "{{ (now() + timedelta(days=1)).date() }}"
      slot: dinner
      recipe_id: "{{ imported.recipe.id }}"
```

## Assist

With **Tools for Assist** enabled (default), voice assistants that use the **Device control**
API get these tools:

| Tool | Use |
|---|---|
| `gustl__search_recipes`, `gustl__get_recipe` | Find recipes; get one, scaled to other servings. Names may be inexact. |
| `gustl__create_recipe`, `gustl__import_recipe` | Save a new recipe the assistant wrote down, or import one from a link. |
| `gustl__suggest_meal` | Recipes for the ingredients you have, with what is missing. |
| `gustl__get_meal_plan`, `gustl__set_meal`, `gustl__plan_meals` | Read and change the meal plan, plan the coming days. |
| `gustl__add_to_shopping_list` | Put items on the Gustl shopping list. |
| `gustl__get_pantry`, `gustl__add_to_pantry` | Read and fill the pantry. |
| `gustl__cooking` | Cooking mode by voice: start, status, next, previous, repeat, go to a step, timer, finish. |

Example: "Was gibt es heute Abend?", "Was kann ich mit Zucchini und Feta kochen?",
"Speichere ein Rezept für Nudeln mit Pesto und plane es für morgen",
"Plane die nächste Woche, aber am Freitag Pizza.", "Wir kochen jetzt Linsen-Dal", "Nächster
Schritt", "Stell den Timer".

## Repairs

If the AI task entity chosen in the options no longer exists, Gustl shows a repair issue and
plans without AI until another entity is chosen.

## Triggers and conditions

In the automation editor Gustl offers its own triggers and conditions (search for "Gustl"):

| Trigger | Fires | Variables (`trigger.…`) |
|---|---|---|
| `gustl.cooking_started` | when cooking mode starts | `recipe_id`, `recipe`, `servings`, `meal_uid` |
| `gustl.cooking_step` | at every cooking step | `recipe`, `step`, `total_steps`, `text`, `duration_s`, `temperature_c` |
| `gustl.cooking_finished` | when cooking mode ends; option `result`: any, cooked or cancelled | `recipe_id`, `recipe`, `cooked` |
| `gustl.meal_starts_soon` | `minutes` (default 60) before a planned meal; option `slot` | `title`, `slot`, `start`, `recipe_id`, `meal` |
| `gustl.pantry_item_expiring` | once a day at `time` (default 08:00) for every pantry item due in `days` days (default 1) | `summary`, `due`, `item` |

| Condition | Passes when |
|---|---|
| `gustl.is_cooking` | cooking mode is active |
| `gustl.meal_planned` | a meal is planned and not cooked yet; options `day` (today, tomorrow) and `slot` |

Example: take the meat out of the freezer the evening before.

```yaml
triggers:
  - trigger: gustl.meal_starts_soon
    options:
      slot: dinner
      minutes: 1440
actions:
  - action: notify.mobile_app_phone
    data:
      message: "Morgen gibt es {{ trigger.title }} – an Auftauen denken?"
```

## Events

| Event | Data |
|---|---|
| `gustl_plan_updated` | `start_date`, `end_date` |
| `gustl_shopping_list_generated` | `start_date`, `end_date`, `items` |
| `gustl_cooking_started` | `recipe_id`, `recipe`, `servings`, `meal_uid` |
| `gustl_cooking_step` | `recipe_id`, `recipe`, `step`, `total_steps`, `text`, `duration_s`, `temperature_c` |
| `gustl_cooking_finished` | `recipe_id`, `recipe`, `name`, `cooked` |

### Kitchen appliances

Gustl does not talk to appliances itself. Choose a script under **Options → Kitchen**; it runs at
every cooking step with the variables of `gustl_cooking_step`. Example: preheat the oven when a
step mentions a temperature.

```yaml
alias: Gustl – Ofen vorheizen
mode: restart
sequence:
  - condition: template
    value_template: "{{ temperature_c is not none }}"
  - action: climate.set_temperature   # or your oven's own action
    target:
      entity_id: climate.backofen
    data:
      temperature: "{{ temperature_c }}"
```

The same works with an automation on the event:

```yaml
triggers:
  - trigger: event
    event_type: gustl_cooking_step
conditions:
  - condition: template
    value_template: "{{ trigger.event.data.step == 1 }}"
actions:
  - action: light.turn_on
    target:
      entity_id: light.kuche
```

## Examples

Send the shopping list to your phone on Saturday morning:

```yaml
triggers:
  - trigger: time
    at: "08:00:00"
conditions:
  - condition: time
    weekday: sat
actions:
  - action: gustl.generate_shopping_list
    response_variable: list
  - action: notify.mobile_app_phone
    data:
      title: Einkaufsliste
      message: "{{ list['items'] | map(attribute='summary') | join(', ') }}"
```

Remind the household at 17:00 what is for dinner:

```yaml
triggers:
  - trigger: time
    at: "17:00:00"
conditions:
  - condition: template
    value_template: "{{ state_attr('sensor.gustl_next_meal', 'slot') == 'dinner' }}"
actions:
  - action: notify.family
    data:
      message: "Heute Abend: {{ states('sensor.gustl_next_meal') }}"
```

## How data is updated

Gustl has no polling and no cloud connection. All data lives in Home Assistant and every change
(panel, action, calendar, to-do list, Assist) updates the entities immediately. The next-meal
sensor is also recalculated every 15 minutes and the expiring-soon sensor at midnight. Recipe
pages are only fetched when you import them.

## Known limitations

- Only one Gustl instance (one household) per Home Assistant.
- Kitchen timers are kept in memory and are lost on a restart; a running cooking session too.
- Import without AI needs schema.org/Recipe data on the page; some sites block automated
  requests.
- Quantities are converted within metric units only (g/kg, ml/l); cups, spoons and pieces are
  not converted into weights. The pantry is subtracted only for matching unit families.
- Diet and exclusion checks are based on ingredient names; check imported recipes.
- AI results depend on the AI provider you configured; Gustl checks plans and imports, but not
  the taste.

## Troubleshooting

- **"No AI task entity available":** set up an integration that provides an AI task entity and choose
  it as the preferred AI task entity in Home Assistant's settings, or in Gustl's options. Without AI, URL
  import with schema.org data, rule-based planning and everything else still works.
- **The chat in the panel does not use my AI assistant (e.g. Google Gemini):** the chat uses
  the agent of your **preferred** Assist pipeline (**Settings → Voice assistants**; the star marks
  the preferred one), or the pipeline you pick next to the input. Make the pipeline with Gemini
  the preferred one. So that the agent knows Gustl's recipes, plan, pantry and shopping list,
  select **Device control** under **AI tools** in the agent's options and keep **Tools for Assist**
  enabled in Gustl's options.
- **"New ideas" says to set up an AI task entity although Gemini is set up:** ideas, AI
  planning and imports use **AI Task**, not the conversation agent. Add the AI task service of
  your provider (for Google Gemini: **Settings → Devices & services → Google Generative AI →
  Add AI task**), then choose it as the data generation entity under **AI suggestions** in
  Home Assistant's settings, or in Gustl's options.
- **Import from a URL fails:** the page may block requests or have no recipe data; copy the
  recipe text and import it as text.
- **The panel shows an old version after an update:** reload the browser (the bundle is cached
  by version, so a hard reload is rarely needed).
- **The cards are not in the card picker:** open the Gustl panel once or reload the page; the
  cards are loaded with the frontend.
- **Debug logs:** add to `configuration.yaml`

  ```yaml
  logger:
    logs:
      custom_components.gustl: debug
  ```

  and download the diagnostics from **Settings → Devices & services → Gustl**.

## Data and privacy

Everything is stored locally in Home Assistant (`.storage/gustl.*`) and included in backups.
Gustl does not use its own AI services or API keys. AI features run through Home Assistant's
AI Task with the provider you configured. For planning, the AI receives the slots with their
available minutes, the names, ids, tags and times of suitable recipes, the household size and
your wishes. For imports, it receives the page text, the text or the photo you gave. For meal
ideas ("What can I cook?"), it receives your diet, the food at hand (pantry or what you typed),
the maximum time, the names of your recipes (so it suggests new dishes) and your wishes;
exclusions and dislikes are not sent but checked by Gustl afterwards. The chat in the panel goes
to your Assist agent like any voice request.

## Removal

1. **Settings → Devices & services → Gustl → ⋮ → Delete.**
2. Optionally remove `.storage/gustl.recipes`, `.storage/gustl.plan`,
   `.storage/gustl.shopping` and `.storage/gustl.pantry` from your configuration folder to delete all recipes and plans.
3. If installed from the Marketplace, uninstall Gustl there.

<!-- ha-marketplace:exclude-start -->
## Development

Requirements: [uv](https://docs.astral.sh/uv/) (installs Python 3.14 itself), Node.js LTS for the
frontend. Works the same on Linux, macOS and in the devcontainer.

```bash
scripts/setup     # create .venv with Home Assistant 2026.12 and the test tools
scripts/develop   # start Home Assistant on http://localhost:8123 with Gustl loaded
scripts/lint      # ruff format, ruff check, mypy
scripts/test      # pytest with coverage
python3 scripts/translations.py  # regenerate translations/de.json and en.json
cd frontend && npm ci && npm run build  # rebuild custom_components/gustl/frontend/gustl.js
```

The frontend (Lit, TypeScript) lives in `frontend/src`. The built bundle is committed so the
integration installs without a build step; CI checks that it is up to date.

### Releasing

1. Raise the version: `python3 scripts/version.py set 0.3.0` (manifest, pyproject, uv.lock,
   package.json), commit and merge to `main`.
2. On GitHub, open **Actions → Release → Run workflow** on `main`. Alternatively push a tag:
   `git tag v0.3.0 && git push origin v0.3.0`.

The release pipeline (`.github/workflows/release.yaml`) checks the version (and that it is not
released yet), runs lint, types, tests, the frontend build and hassfest, and publishes a
GitHub release with generated notes and `gustl.zip`. The Marketplace shows the new version
within a few hours. Tags like `v0.3.0-beta.1` become pre-releases. Dependabot keeps actions,
npm and Python dependencies up to date.

The architecture and the reasoning behind it are in [docs/ARCHITEKTUR.md](docs/ARCHITEKTUR.md).
<!-- ha-marketplace:exclude-end -->

## License

MIT
