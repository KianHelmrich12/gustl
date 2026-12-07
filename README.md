# Gustl

Recipes, meal planning, shopping lists and cooking for Home Assistant – built on Home
Assistant's own building blocks (calendar, to-do, AI Task, Assist) instead of a separate app.

> **Status:** early development (0.1). Recipes, the meal plan calendar, the shopping list,
> import (URL, text, photo), meal planning with or without AI and the Assist tools work.
> Cooking mode, the panel and the pantry follow.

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
  (salt, pepper, water) skipped and items sorted by supermarket aisle. Your own items stay.

## Requirements

- Home Assistant **2026.12** or newer.

## Installation

### Marketplace

1. In Home Assistant, open **Settings → Marketplace** and search for **Gustl**.
2. Install it. A restart is not needed for the first installation.
3. Continue with [Setup](#setup).

<!-- ha-marketplace:exclude-start -->
### Manual

1. Copy `custom_components/gustl` into the `custom_components` folder of your Home Assistant
   configuration.
2. Restart Home Assistant.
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
- **AI and Assist:** AI task entity used for AI features (empty = the preferred one from the
  Home Assistant settings) and whether Gustl offers its tools to Assist.

Changing options reloads the integration; your data is kept.

## Entities

| Entity | Description |
|---|---|
| `calendar.gustl_meal_plan` (`calendar.gustl_essensplan` in German) | The meal plan. Every planned meal is an event. Create, move and delete meals in the calendar; a meal whose title matches a recipe name is linked to that recipe. |
| `todo.gustl_shopping_list` (`todo.gustl_einkaufsliste`) | The shopping list. Items you add are parsed ("2 l Milch") and sorted into an aisle. |

## Actions

All actions are under the `gustl` domain. Most return data (`response_variable`).

| Action | What it does |
|---|---|
| `gustl.import_recipe` | Import a recipe from a `url`, a `text` or an `image` (photo). Pages without schema.org/Recipe, text and photos need AI Task; photos need an AI task entity that supports attachments. Importing the same URL again returns the stored recipe unless `update_existing: true`. |
| `gustl.create_recipe` / `gustl.update_recipe` / `gustl.delete_recipe` | Manage recipes. Ingredients are lines like `200 g Mehl`, steps are plain text. |
| `gustl.get_recipe` | Return a recipe, scaled to `servings` if given. |
| `gustl.search_recipes` | Search by text, ingredients, tags and maximum time. |
| `gustl.set_meal` / `gustl.clear_meal` | Plan or remove a meal (`date`, `slot`, `recipe_id` or `title`). `leftovers: true` plans the leftovers of an earlier meal with the same recipe and makes that one "cook double". |
| `gustl.get_meal_plan` | Return the planned meals of a period (default: the next 7 days). |
| `gustl.generate_plan` | Plan the free meals of `days` days from `start_date` (default: 7 days from today). Optional: `slots`, `wishes`, `overwrite` (also replan planned meals), `dry_run` (return without saving), `use_ai` (default: AI if set up, falling back to the rule-based planner; `false`: never). Returns the meals and the slots that could not be filled. |
| `gustl.generate_shopping_list` | Build the shopping list from the plan (default: the next 7 days). Generated items are replaced, your own items stay. |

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
| `gustl__suggest_meal` | Recipes for the ingredients you have, with what is missing. |
| `gustl__get_meal_plan`, `gustl__set_meal`, `gustl__plan_meals` | Read and change the meal plan, plan the coming days. |
| `gustl__add_to_shopping_list` | Put items on the Gustl shopping list. |

Example: "Was gibt es heute Abend?", "Was kann ich mit Zucchini und Feta kochen?",
"Plane die nächste Woche, aber am Freitag Pizza."

## Repairs

If the AI task entity chosen in the options no longer exists, Gustl shows a repair issue and
plans without AI until another entity is chosen.

## Events

| Event | Data |
|---|---|
| `gustl_plan_updated` | `start_date`, `end_date` |
| `gustl_shopping_list_generated` | `start_date`, `end_date`, `items` |

## Data and privacy

Everything is stored locally in Home Assistant (`.storage/gustl.*`) and included in backups.
Gustl does not use its own AI services or API keys. AI features run through Home Assistant's
AI Task with the provider you configured. For planning, the AI receives the slots with their
available minutes, the names, ids, tags and times of suitable recipes, the household size and
your wishes. For imports, it receives the page text, the text or the photo you gave.

## Removal

1. **Settings → Devices & services → Gustl → ⋮ → Delete.**
2. Optionally remove `.storage/gustl.recipes`, `.storage/gustl.plan` and
   `.storage/gustl.shopping` from your configuration folder to delete all recipes and plans.
3. If installed from the Marketplace, uninstall Gustl there.

<!-- ha-marketplace:exclude-start -->
## Development

Requirements: [uv](https://docs.astral.sh/uv/) (installs Python 3.14 itself), Node.js LTS for the
frontend later. Works the same on Linux, macOS and in the devcontainer.

```bash
scripts/setup     # create .venv with Home Assistant 2026.12 and the test tools
scripts/develop   # start Home Assistant on http://localhost:8123 with Gustl loaded
scripts/lint      # ruff format, ruff check, mypy
scripts/test      # pytest with coverage
python3 scripts/translations.py  # regenerate translations/de.json and en.json
```

The architecture and the reasoning behind it are in [docs/ARCHITEKTUR.md](docs/ARCHITEKTUR.md).
<!-- ha-marketplace:exclude-end -->

## License

MIT
