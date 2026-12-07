"""Generate translations/de.json and translations/en.json from one source.

Run from the repository root: python3 scripts/translations.py
"""

import json
from pathlib import Path

OUT = (
    Path(__file__).resolve().parent.parent
    / "custom_components"
    / "gustl"
    / "translations"
)


def T(de, en):
    return {"de": de, "en": en}


recipe_fields = {
    "recipe_id": (
        T("Rezept-ID", "Recipe ID"),
        T(
            "ID des Rezepts, z. B. aus der Suche.",
            "ID of the recipe, e.g. from a search.",
        ),
    ),
    "name": (T("Name", "Name"), T("Name des Rezepts.", "Name of the recipe.")),
    "description": (
        T("Beschreibung", "Description"),
        T("Kurze Beschreibung.", "Short description."),
    ),
    "servings": (
        T("Portionen", "Servings"),
        T("Anzahl der Portionen.", "Number of servings."),
    ),
    "ingredients": (
        T("Zutaten", "Ingredients"),
        T(
            "Eine Zutat pro Zeile, z. B. „200 g Mehl“.",
            'One ingredient per line, e.g. "200 g flour".',
        ),
    ),
    "steps": (
        T("Schritte", "Steps"),
        T("Ein Arbeitsschritt pro Eintrag.", "One preparation step per entry."),
    ),
    "tags": (
        T("Schlagwörter", "Tags"),
        T(
            "Zum Beispiel „vegetarisch“ oder „schnell“.",
            'For example "vegetarian" or "quick".',
        ),
    ),
    "prep_minutes": (
        T("Vorbereitungszeit", "Preparation time"),
        T("Vorbereitungszeit in Minuten.", "Preparation time in minutes."),
    ),
    "cook_minutes": (
        T("Koch-/Backzeit", "Cooking time"),
        T("Koch- oder Backzeit in Minuten.", "Cooking or baking time in minutes."),
    ),
    "total_minutes": (
        T("Gesamtzeit", "Total time"),
        T("Gesamtzeit in Minuten.", "Total time in minutes."),
    ),
    "source_url": (
        T("Quelle", "Source"),
        T("Webadresse der Quelle.", "Web address of the source."),
    ),
    "notes": (
        T("Notizen", "Notes"),
        T("Eigene Notizen zum Rezept.", "Your own notes on the recipe."),
    ),
}


def fields(*names, extra=None):
    d = {n: recipe_fields[n] for n in names if n in recipe_fields}
    d.update(extra or {})
    return d


date_fields = {
    "start_date": (
        T("Startdatum", "Start date"),
        T("Erster Tag. Standard: heute.", "First day. Default: today."),
    ),
    "end_date": (
        T("Enddatum", "End date"),
        T(
            "Letzter Tag. Standard: sechs Tage nach dem Start.",
            "Last day. Default: six days after the start.",
        ),
    ),
}

services = {
    "import_recipe": (
        T("Rezept importieren", "Import recipe"),
        T(
            "Importiert ein Rezept von einer Webseite, aus Text oder von einem Foto. Webseiten ohne schema.org/Recipe, Text und Fotos werden per AI Task gelesen.",
            "Imports a recipe from a web page, text or a photo. Pages without schema.org/Recipe, text and photos are read with AI Task.",
        ),
        {
            "url": (
                T("URL", "URL"),
                T("Adresse der Rezeptseite.", "Address of the recipe page."),
            ),
            "text": (
                T("Text", "Text"),
                T(
                    "Rezept als Text, z. B. aus einer Nachricht.",
                    "Recipe as text, e.g. from a message.",
                ),
            ),
            "image": (
                T("Foto", "Photo"),
                T(
                    "Foto eines Rezepts, z. B. aus einem Kochbuch. Die AI-Task-Entität muss Anhänge unterstützen.",
                    "Photo of a recipe, e.g. from a cookbook. The AI task entity must support attachments.",
                ),
            ),
            "update_existing": (
                T("Vorhandenes aktualisieren", "Update existing"),
                T(
                    "Ein bereits von dieser Adresse importiertes Rezept neu einlesen.",
                    "Re-read a recipe already imported from this address.",
                ),
            ),
        },
    ),
    "create_recipe": (
        T("Rezept anlegen", "Create recipe"),
        T("Legt ein neues Rezept an.", "Creates a new recipe."),
        fields(
            "name",
            "description",
            "servings",
            "ingredients",
            "steps",
            "tags",
            "prep_minutes",
            "cook_minutes",
            "total_minutes",
            "source_url",
            "notes",
        ),
    ),
    "update_recipe": (
        T("Rezept ändern", "Update recipe"),
        T(
            "Ändert die angegebenen Felder eines Rezepts.",
            "Changes the given fields of a recipe.",
        ),
        fields(
            "recipe_id",
            "name",
            "description",
            "servings",
            "ingredients",
            "steps",
            "tags",
            "prep_minutes",
            "cook_minutes",
            "total_minutes",
            "source_url",
            "notes",
        ),
    ),
    "delete_recipe": (
        T("Rezept löschen", "Delete recipe"),
        T(
            "Löscht ein Rezept. Geplante Mahlzeiten bleiben als Freitext erhalten.",
            "Deletes a recipe. Planned meals are kept as free text.",
        ),
        fields("recipe_id"),
    ),
    "get_recipe": (
        T("Rezept abrufen", "Get recipe"),
        T(
            "Gibt ein Rezept zurück, auf Wunsch auf andere Portionen umgerechnet.",
            "Returns a recipe, optionally scaled to other servings.",
        ),
        fields("recipe_id", "servings"),
    ),
    "search_recipes": (
        T("Rezepte suchen", "Search recipes"),
        T(
            "Sucht Rezepte nach Text, Zutaten, Schlagwörtern und Zeit.",
            "Searches recipes by text, ingredients, tags and time.",
        ),
        {
            "query": (
                T("Suchtext", "Query"),
                T(
                    "Text in Name, Beschreibung oder Schlagwörtern.",
                    "Text in name, description or tags.",
                ),
            ),
            "ingredients": (
                T("Zutaten", "Ingredients"),
                T(
                    "Alle diese Zutaten müssen vorkommen.",
                    "All of these ingredients must be used.",
                ),
            ),
            "tags": (
                T("Schlagwörter", "Tags"),
                T(
                    "Alle diese Schlagwörter müssen gesetzt sein.",
                    "All of these tags must be set.",
                ),
            ),
            "max_minutes": (
                T("Höchstens Minuten", "Maximum minutes"),
                T("Maximale Gesamtzeit.", "Maximum total time."),
            ),
            "limit": (
                T("Anzahl", "Limit"),
                T("Maximale Anzahl an Treffern.", "Maximum number of results."),
            ),
        },
    ),
    "set_meal": (
        T("Mahlzeit planen", "Plan meal"),
        T(
            "Setzt ein Rezept oder einen Freitext in einen Slot des Essensplans.",
            "Puts a recipe or free text into a slot of the meal plan.",
        ),
        {
            "date": (T("Datum", "Date"), T("Tag der Mahlzeit.", "Day of the meal.")),
            "slot": (
                T("Mahlzeit", "Meal"),
                T("Frühstück, Mittag- oder Abendessen.", "Breakfast, lunch or dinner."),
            ),
            "recipe_id": recipe_fields["recipe_id"],
            "title": (
                T("Titel", "Title"),
                T(
                    "Freitext, falls kein Rezept gewählt ist.",
                    "Free text if no recipe is chosen.",
                ),
            ),
            "servings": (
                T("Portionen", "Servings"),
                T("Standard: Haushaltsgröße.", "Default: household size."),
            ),
            "note": (
                T("Notiz", "Note"),
                T("Notiz zur Mahlzeit.", "Note for the meal."),
            ),
            "cook_double": (
                T("Doppelt kochen", "Cook double"),
                T(
                    "Doppelte Menge für Reste kochen.",
                    "Cook a double batch for leftovers.",
                ),
            ),
            "leftovers": (
                T("Reste", "Leftovers"),
                T(
                    "Reste einer früheren Mahlzeit mit demselben Rezept essen. Diese wird dann doppelt gekocht.",
                    "Eat leftovers of an earlier meal with the same recipe. That meal is then cooked double.",
                ),
            ),
        },
    ),
    "clear_meal": (
        T("Mahlzeit entfernen", "Clear meal"),
        T(
            "Entfernt eine Mahlzeit aus dem Essensplan.",
            "Removes a meal from the meal plan.",
        ),
        {
            "date": (T("Datum", "Date"), T("Tag der Mahlzeit.", "Day of the meal.")),
            "slot": (
                T("Mahlzeit", "Meal"),
                T("Frühstück, Mittag- oder Abendessen.", "Breakfast, lunch or dinner."),
            ),
        },
    ),
    "get_meal_plan": (
        T("Essensplan abrufen", "Get meal plan"),
        T(
            "Gibt die geplanten Mahlzeiten eines Zeitraums zurück.",
            "Returns the planned meals of a period.",
        ),
        date_fields,
    ),
    "generate_plan": (
        T("Essensplan erstellen", "Generate meal plan"),
        T(
            "Plant freie Mahlzeiten mit Rezepten aus der Sammlung. Beachtet Ernährungsform, Ausschlüsse, Kochzeit und Wiederholungen. Mit AI Task wählt die KI aus passenden Rezepten, sonst wird regelbasiert geplant.",
            "Plans free meals with recipes from the collection. Respects diet, exclusions, cooking time and repeats. With AI Task the AI picks from suitable recipes, otherwise a rule-based plan is made.",
        ),
        {
            "start_date": (
                T("Startdatum", "Start date"),
                T("Erster Tag. Standard: heute.", "First day. Default: today."),
            ),
            "days": (T("Tage", "Days"), T("Anzahl der Tage.", "Number of days.")),
            "slots": (
                T("Mahlzeiten", "Meals"),
                T(
                    "Standard: die Mahlzeiten aus den Optionen.",
                    "Default: the meals from the options.",
                ),
            ),
            "wishes": (
                T("Wünsche", "Wishes"),
                T(
                    "Zum Beispiel „mehr Fisch, am Freitag Pizza“. Nur mit KI.",
                    'For example "more fish, pizza on Friday". AI only.',
                ),
            ),
            "overwrite": (
                T("Überschreiben", "Overwrite"),
                T(
                    "Auch bereits geplante Mahlzeiten neu planen.",
                    "Also replan meals that are already planned.",
                ),
            ),
            "dry_run": (
                T("Nur Vorschlag", "Suggestion only"),
                T(
                    "Plan zurückgeben, aber nicht speichern.",
                    "Return the plan without saving it.",
                ),
            ),
            "use_ai": (
                T("KI verwenden", "Use AI"),
                T(
                    "Standard: KI, wenn eingerichtet. Aus: immer regelbasiert.",
                    "Default: AI if set up. Off: always rule-based.",
                ),
            ),
        },
    ),
    "start_cooking": (
        T("Kochen starten", "Start cooking"),
        T(
            "Startet den Kochmodus für ein Rezept oder eine geplante Mahlzeit. Ohne Angaben wird die nächste geplante Mahlzeit gekocht.",
            "Starts cooking mode for a recipe or a planned meal. Without details, the next planned meal is cooked.",
        ),
        {
            "recipe_id": recipe_fields["recipe_id"],
            "date": (
                T("Datum", "Date"),
                T("Tag der geplanten Mahlzeit.", "Day of the planned meal."),
            ),
            "slot": (
                T("Mahlzeit", "Meal"),
                T("Frühstück, Mittag- oder Abendessen.", "Breakfast, lunch or dinner."),
            ),
            "servings": (
                T("Portionen", "Servings"),
                T(
                    "Standard: aus dem Plan oder die Haushaltsgröße.",
                    "Default: from the plan or the household size.",
                ),
            ),
        },
    ),
    "cooking_step": (
        T("Kochschritt wechseln", "Change cooking step"),
        T(
            "Geht im Kochmodus zum nächsten, vorigen oder einem bestimmten Schritt.",
            "Goes to the next, previous or a given step in cooking mode.",
        ),
        {
            "action": (
                T("Richtung", "Direction"),
                T(
                    "Nächster, voriger, erster oder letzter Schritt.",
                    "Next, previous, first or last step.",
                ),
            ),
            "step": (
                T("Schritt", "Step"),
                T(
                    "Nummer des Schritts; hat Vorrang vor der Richtung.",
                    "Number of the step; takes precedence over the direction.",
                ),
            ),
        },
    ),
    "start_cooking_timer": (
        T("Kochtimer starten", "Start cooking timer"),
        T(
            "Startet einen Timer mit der Zeit aus dem Schritt.",
            "Starts a timer with the time from the step.",
        ),
        {
            "step": (
                T("Schritt", "Step"),
                T("Standard: der aktuelle Schritt.", "Default: the current step."),
            ),
        },
    ),
    "finish_cooking": (
        T("Kochen beenden", "Finish cooking"),
        T("Beendet den Kochmodus.", "Ends cooking mode."),
        {
            "cooked": (
                T("Gekocht", "Cooked"),
                T(
                    "Rezept und Mahlzeit als gekocht markieren.",
                    "Mark the recipe and the meal as cooked.",
                ),
            ),
        },
    ),
    "suggest_meals": (
        T("Was kann ich kochen?", "What can I cook?"),
        T(
            "Schlägt passende Rezepte aus der Sammlung vor und – mit KI – neue Ideen, für die angegebenen Zutaten oder den Vorrat.",
            "Suggests matching recipes from the collection and – with AI – new ideas, for the given ingredients or the pantry.",
        ),
        {
            "ingredients": (
                T("Zutaten", "Ingredients"),
                T(
                    "Was da ist. Leer lassen, um den Vorrat zu nutzen.",
                    "What is at hand. Leave empty to use the pantry.",
                ),
            ),
            "wishes": (
                T("Wünsche", "Wishes"),
                T(
                    "Für die KI-Ideen, z. B. „schnell, gern scharf“.",
                    "For the AI ideas, e.g. “quick, spicy please”.",
                ),
            ),
            "max_minutes": (
                T("Höchstens Minuten", "Maximum minutes"),
                T("Höchste Gesamtzeit.", "Maximum total time."),
            ),
            "ideas": (
                T("KI-Ideen", "AI ideas"),
                T(
                    "Wie viele neue Rezeptideen die KI vorschlagen soll (0 = keine).",
                    "How many new recipe ideas the AI should suggest (0 = none).",
                ),
            ),
            "use_ai": (
                T("KI nutzen", "Use AI"),
                T(
                    "Leer: KI, wenn eingerichtet. Aus: nie. An: Fehler, wenn keine KI verfügbar ist.",
                    "Empty: AI if set up. Off: never. On: fail if no AI is available.",
                ),
            ),
        },
    ),
    "add_to_shopping_list": (
        T("Auf die Einkaufsliste", "Add to shopping list"),
        T(
            "Setzt Einträge oder die Zutaten eines Rezepts auf die Gustl-Einkaufsliste.",
            "Puts items or the ingredients of a recipe on the Gustl shopping list.",
        ),
        {
            "items": (
                T("Einträge", "Items"),
                T("Z. B. „2 l Milch“.", "E.g. “2 l milk”."),
            ),
            **fields("recipe_id", "servings"),
            "only_missing": (
                T("Nur Fehlendes", "Only missing"),
                T(
                    "Zutaten, die im Vorrat sind, und Grundzutaten wie Salz weglassen.",
                    "Leave out ingredients that are in the pantry and staples such as salt.",
                ),
            ),
            "ingredients": (
                T("Was da ist", "At hand"),
                T(
                    "Mit „Nur Fehlendes“: diese Zutaten statt des Vorrats als vorhanden zählen.",
                    "With “Only missing”: count these ingredients as at hand instead of the pantry.",
                ),
            ),
        },
    ),
    "import_file": (
        T("Rezepte aus Datei importieren", "Import recipes from a file"),
        T(
            "Importiert Rezepte aus einem Export von Mealie oder Tandoor oder aus schema.org-JSON (.zip oder .json).",
            "Imports recipes from a Mealie or Tandoor export or from schema.org JSON (.zip or .json).",
        ),
        {
            "path": (
                T("Pfad", "Path"),
                T(
                    "Pfad zur Datei, relativ zum Konfigurationsordner (z. B. www/mealie.zip) oder absolut. Erlaubt sind www, die Medienordner und Ordner aus allowlist_external_dirs.",
                    "Path of the file, relative to the configuration folder (e.g. www/mealie.zip) or absolute. Allowed are www, the media folders and folders in allowlist_external_dirs.",
                ),
            ),
            "update_existing": (
                T("Vorhandene aktualisieren", "Update existing"),
                T(
                    "Rezepte mit gleicher Quelle oder gleichem Namen überschreiben statt überspringen.",
                    "Overwrite recipes with the same source or name instead of skipping them.",
                ),
            ),
        },
    ),
    "consume_pantry": (
        T("Vom Vorrat abbuchen", "Take from the pantry"),
        T(
            "Zieht die Zutaten eines Rezepts vom Vorrat ab. Nur Einträge mit Menge in passender Einheit werden verringert; was aufgebraucht ist, wird entfernt.",
            "Takes the ingredients of a recipe out of the pantry. Only items with a quantity in a matching unit are reduced; what is used up is removed.",
        ),
        fields(
            "recipe_id",
            "servings",
            extra={
                "dry_run": (
                    T("Nur anzeigen", "Preview only"),
                    T(
                        "Änderungen zurückgeben, aber nicht speichern.",
                        "Return the changes without saving them.",
                    ),
                )
            },
        ),
    ),
    "generate_shopping_list": (
        T("Einkaufsliste erzeugen", "Generate shopping list"),
        T(
            "Erzeugt die Einkaufsliste aus dem Essensplan. Was im Vorrat ist, wird abgezogen. Zuvor erzeugte Einträge werden ersetzt, eigene bleiben.",
            "Builds the shopping list from the meal plan. What is in the pantry is subtracted. Previously generated items are replaced, manual ones are kept.",
        ),
        date_fields,
    ),
}

exceptions = {
    "not_loaded": T(
        "Gustl ist nicht eingerichtet oder nicht geladen.",
        "Gustl is not set up or not loaded.",
    ),
    "recipe_not_found": T(
        "Rezept {recipe_id} gibt es nicht.", "Recipe {recipe_id} does not exist."
    ),
    "meal_not_found": T("Mahlzeit {uid} gibt es nicht.", "Meal {uid} does not exist."),
    "item_not_found": T("Eintrag {uid} gibt es nicht.", "Item {uid} does not exist."),
    "invalid_range": T(
        "Das Enddatum liegt vor dem Startdatum.",
        "The end date is before the start date.",
    ),
    "fetch_failed": T(
        "Die Seite {url} konnte nicht geladen werden: {error}",
        "Could not load {url}: {error}",
    ),
    "nothing_to_add": T(
        "Es gibt nichts hinzuzufügen.",
        "There is nothing to add.",
    ),
    "path_not_allowed": T(
        "Auf {path} darf Home Assistant nicht zugreifen. Lege die Datei in den Ordner www oder media oder erlaube ihren Ordner mit allowlist_external_dirs.",
        "Home Assistant may not access {path}. Put the file into the www or media folder or allow its folder with allowlist_external_dirs.",
    ),
    "import_file_failed": T(
        "{path} konnte nicht gelesen werden: {error}",
        "Could not read {path}: {error}",
    ),
    "no_recipes_in_file": T(
        "In {path} wurden keine Rezepte gefunden.",
        "No recipes were found in {path}.",
    ),
    "no_recipe_found": T(
        "Auf {url} wurde kein Rezept (schema.org/Recipe) gefunden.",
        "No recipe (schema.org/Recipe) found on {url}.",
    ),
    "meal_needs_recipe_or_title": T(
        "Bitte ein Rezept oder einen Titel angeben.", "Please give a recipe or a title."
    ),
    "import_needs_source": T(
        "Bitte eine URL, einen Text oder ein Foto angeben.",
        "Please give a URL, a text or a photo.",
    ),
    "ai_unavailable": T(
        "AI Task ist nicht eingerichtet. Richte eine KI-Integration ein und wähle in den Gustl-Optionen eine AI-Task-Entität.",
        "AI Task is not set up. Set up an AI integration and choose an AI task entity in the Gustl options.",
    ),
    "ai_unavailable_reason": T(
        "AI Task kann nicht verwendet werden: {error}",
        "AI Task cannot be used: {error}",
    ),
    "text_needs_ai": T(
        "Ohne KI liest Gustl nur Rezepttexte mit dem Namen in der ersten Zeile und "
        "den Abschnitten „Zutaten:“ und „Zubereitung:“. Ergänze sie oder wähle in "
        "den Gustl-Optionen eine AI-Task-Entität.",
        "Without AI, Gustl only reads recipe texts with the name on the first line "
        'and the sections "Ingredients:" and "Instructions:". Add them or choose an '
        "AI task entity in the Gustl options.",
    ),
    "ai_failed": T(
        "Die KI-Anfrage ist fehlgeschlagen: {error}", "The AI request failed: {error}"
    ),
    "ai_invalid_response": T(
        "Die KI hat keine verwertbare Antwort geliefert.",
        "The AI did not return a usable answer.",
    ),
    "ai_no_recipe": T(
        "Die KI hat kein Rezept gefunden.", "The AI did not find a recipe."
    ),
    "not_cooking": T("Gerade wird nichts gekocht.", "Nothing is being cooked."),
    "nothing_to_cook": T(
        "Bitte ein Rezept angeben – es ist keine Mahlzeit mit Rezept geplant.",
        "Please give a recipe – no meal with a recipe is planned.",
    ),
    "recipe_has_no_steps": T(
        "Das Rezept „{name}“ hat keine Schritte.", 'The recipe "{name}" has no steps.'
    ),
    "invalid_step": T("Diesen Schritt gibt es nicht.", "This step does not exist."),
    "step_has_no_time": T(
        "Dieser Schritt hat keine Zeitangabe.", "This step has no time."
    ),
    "no_timer_list": T(
        "Die Kochtimer sind nicht verfügbar.", "The cooking timers are not available."
    ),
    "no_leftovers_source": T(
        "In den sieben Tagen davor gibt es keine Mahlzeit mit diesem Rezept, deren Reste es geben könnte.",
        "There is no meal with this recipe in the seven days before that could leave leftovers.",
    ),
}

household_data = {
    "household_size": (
        T("Personen im Haushalt", "People in the household"),
        T(
            "Standardportionen für Planung und Einkauf.",
            "Default servings for planning and shopping.",
        ),
    ),
    "language": (
        T("Sprache", "Language"),
        T(
            "Sprache für Einkaufsliste, Mengen und KI-Texte.",
            "Language for the shopping list, quantities and AI texts.",
        ),
    ),
    "diet": (
        T("Ernährungsform", "Diet"),
        T(
            "Wird bei Vorschlägen und der Planung beachtet.",
            "Respected in suggestions and planning.",
        ),
    ),
    "exclusions": (
        T("Ausschlüsse und Unverträglichkeiten", "Exclusions and intolerances"),
        T(
            "Zutaten, die nie vorkommen dürfen. Rezepte damit werden vor der KI-Planung aussortiert; die Liste selbst wird nicht an die KI gegeben.",
            "Ingredients that must never be used. Recipes with them are filtered out before AI planning; the list itself is not sent to the AI.",
        ),
    ),
    "dislikes": (
        T("Abneigungen", "Dislikes"),
        T(
            "Zutaten, die möglichst vermieden werden.",
            "Ingredients to avoid where possible.",
        ),
    ),
}
planning_data = {
    "slots": (
        T("Geplante Mahlzeiten", "Planned meals"),
        T(
            "Welche Mahlzeiten des Tages geplant werden.",
            "Which meals of the day are planned.",
        ),
    ),
    "breakfast_time": (
        T("Uhrzeit Frühstück", "Breakfast time"),
        T("Beginn im Kalender.", "Start in the calendar."),
    ),
    "lunch_time": (
        T("Uhrzeit Mittagessen", "Lunch time"),
        T("Beginn im Kalender.", "Start in the calendar."),
    ),
    "dinner_time": (
        T("Uhrzeit Abendessen", "Dinner time"),
        T("Beginn im Kalender.", "Start in the calendar."),
    ),
    "meal_duration": (
        T("Dauer einer Mahlzeit", "Meal duration"),
        T(
            "Länge der Kalendereinträge in Minuten.",
            "Length of the calendar events in minutes.",
        ),
    ),
    "no_repeat_days": (
        T("Keine Wiederholung innerhalb von", "No repeat within"),
        T(
            "Tage, bis ein Gericht wieder vorgeschlagen wird.",
            "Days before a dish is suggested again.",
        ),
    ),
    "weekday_minutes": (
        T("Kochzeit unter der Woche", "Cooking time on weekdays"),
        T(
            "Maximale Minuten pro Gericht von Montag bis Freitag.",
            "Maximum minutes per dish Monday to Friday.",
        ),
    ),
    "weekend_minutes": (
        T("Kochzeit am Wochenende", "Cooking time on weekends"),
        T(
            "Maximale Minuten pro Gericht am Wochenende.",
            "Maximum minutes per dish on weekends.",
        ),
    ),
    "busy_calendars": (
        T("Termin-Kalender", "Busy calendars"),
        T(
            "Termine aus diesen Kalendern kürzen die Kochzeit davor. Liegt ein Termin auf der Mahlzeit, werden Reste geplant.",
            "Events in these calendars shorten the cooking time before a meal. If an event overlaps the meal, leftovers are planned.",
        ),
    ),
}
kitchen_data = {
    "step_script": (
        T("Skript bei Kochschritten", "Script for cooking steps"),
        T(
            "Wird bei jedem Schritt im Kochmodus gestartet, mit den Variablen recipe, step, text, duration_s und temperature_c – z. B. um den Ofen vorzuheizen.",
            "Started at every step in cooking mode with the variables recipe, step, text, duration_s and temperature_c – e.g. to preheat the oven.",
        ),
    ),
    "shopping_to_pantry": (
        T("Gekauftes in den Vorrat", "Move bought items to the pantry"),
        T(
            "Abgehakte Einträge der Einkaufsliste landen im Vorrat.",
            "Checked-off shopping list items are added to the pantry.",
        ),
    ),
    "consume_pantry": (
        T("Nach dem Kochen abbuchen", "Use up after cooking"),
        T(
            "Wenn ein Rezept fertig gekocht ist, werden die Zutaten vom Vorrat abgezogen (nur Einträge mit Menge).",
            "When a recipe is cooked, its ingredients are taken out of the pantry (only items with a quantity).",
        ),
    ),
    "expiry_days": (
        T("Warnung vor Ablauf", "Expiry warning"),
        T(
            "Tage vor dem Mindesthaltbarkeitsdatum, ab denen ein Vorrat als „bald ablaufend“ gilt.",
            "Days before the best-before date from which a pantry item counts as expiring soon.",
        ),
    ),
}
ai_data = {
    "ai_task_entity": (
        T("AI-Task-Entität", "AI task entity"),
        T(
            "Für Planung und Import mit KI. Leer lassen, um die bevorzugte Entität aus den HA-Einstellungen zu nutzen.",
            "Used for AI planning and import. Leave empty to use the preferred entity from the Home Assistant settings.",
        ),
    ),
    "llm_tools": (
        T("Werkzeuge für Assist", "Tools for Assist"),
        T(
            "Gustl-Werkzeuge (Rezepte, Plan, Einkaufsliste) für Sprachassistenten mit der API „Device control“ bereitstellen.",
            'Provide Gustl tools (recipes, plan, shopping list) to voice assistants that use the "Device control" API.',
        ),
    ),
}


slot_field = (
    T("Mahlzeit", "Meal"),
    T("Nur für diese Mahlzeit des Tages.", "Only for this meal of the day."),
)

triggers = {
    "cooking_started": (
        T("Kochen gestartet", "Cooking started"),
        T(
            "Löst aus, wenn der Kochmodus mit einem Rezept startet.",
            "Triggers when cooking mode starts with a recipe.",
        ),
        {},
    ),
    "cooking_step": (
        T("Kochschritt gewechselt", "Cooking step changed"),
        T(
            "Löst bei jedem Schritt im Kochmodus aus, auch beim ersten. Enthält Text, Dauer und Temperatur des Schritts.",
            "Triggers at every step of cooking mode, including the first. Includes the text, time and temperature of the step.",
        ),
        {},
    ),
    "cooking_finished": (
        T("Kochen beendet", "Cooking finished"),
        T(
            "Löst aus, wenn der Kochmodus endet.",
            "Triggers when cooking mode ends.",
        ),
        {
            "result": (
                T("Ergebnis", "Result"),
                T(
                    "Nur wenn fertig gekocht oder nur wenn abgebrochen.",
                    "Only when cooked or only when cancelled.",
                ),
            )
        },
    ),
    "meal_starts_soon": (
        T("Mahlzeit beginnt bald", "Meal starts soon"),
        T(
            "Löst die gewählte Zeit vor einer geplanten Mahlzeit aus, z. B. zum Auftauen oder Vorheizen.",
            "Triggers the chosen time before a planned meal, e.g. to thaw or preheat.",
        ),
        {
            "slot": slot_field,
            "minutes": (
                T("Vorlauf", "Lead time"),
                T(
                    "Wie viele Minuten vor der Mahlzeit.",
                    "How many minutes before the meal.",
                ),
            ),
        },
    ),
    "pantry_item_expiring": (
        T("Vorrat läuft ab", "Pantry item expiring"),
        T(
            "Löst einmal am Tag für jeden Vorratseintrag aus, dessen Mindesthaltbarkeit in der gewählten Zahl von Tagen endet.",
            "Triggers once a day for every pantry item whose best-before date is the chosen number of days away.",
        ),
        {
            "days": (
                T("Tage vorher", "Days before"),
                T(
                    "0 = am Tag des Ablaufs.",
                    "0 = on the day it expires.",
                ),
            ),
            "time": (
                T("Uhrzeit", "Time"),
                T("Wann am Tag geprüft wird.", "When during the day to check."),
            ),
        },
    ),
}

conditions = {
    "is_cooking": (
        T("Kochmodus aktiv", "Cooking mode active"),
        T(
            "Prüft, ob gerade im Kochmodus gekocht wird.",
            "Tests if cooking mode is active.",
        ),
        {},
    ),
    "meal_planned": (
        T("Mahlzeit geplant", "Meal planned"),
        T(
            "Prüft, ob heute oder morgen eine Mahlzeit geplant und noch nicht gekocht ist.",
            "Tests if a meal is planned today or tomorrow and not cooked yet.",
        ),
        {
            "day": (T("Tag", "Day"), T("Heute oder morgen.", "Today or tomorrow.")),
            "slot": slot_field,
        },
    ),
}


def build(lang):
    pick = lambda t: t[lang]

    def data(d):
        return {k: pick(v[0]) for k, v in d.items()}

    def desc(d):
        return {k: pick(v[1]) for k, v in d.items()}

    user_keys = ["household_size", "language", "diet"]
    user = {k: household_data[k] for k in user_keys}
    user["slots"] = planning_data["slots"]
    out = {
        "config": {
            "step": {
                "user": {
                    "title": pick(T("Gustl einrichten", "Set up Gustl")),
                    "description": pick(
                        T(
                            "Ein paar Angaben zu deinem Haushalt. Alles lässt sich später in den Optionen ändern.",
                            "A few details about your household. Everything can be changed later in the options.",
                        )
                    ),
                    "data": data(user),
                    "data_description": desc(user),
                }
            },
            "abort": {
                "single_instance_allowed": pick(
                    T("Gustl ist bereits eingerichtet.", "Gustl is already set up.")
                )
            },
        },
        "options": {
            "step": {
                "init": {
                    "title": pick(T("Gustl-Einstellungen", "Gustl settings")),
                    "sections": {
                        "household": {
                            "name": pick(T("Haushalt", "Household")),
                            "data": data(household_data),
                            "data_description": desc(household_data),
                        },
                        "planning": {
                            "name": pick(T("Planung", "Planning")),
                            "data": data(planning_data),
                            "data_description": desc(planning_data),
                        },
                        "kitchen": {
                            "name": pick(T("Küche und Vorrat", "Kitchen and pantry")),
                            "data": data(kitchen_data),
                            "data_description": desc(kitchen_data),
                        },
                        "ai": {
                            "name": pick(T("KI und Assist", "AI and Assist")),
                            "data": data(ai_data),
                            "data_description": desc(ai_data),
                        },
                    },
                }
            },
            "error": {
                "no_slots": pick(
                    T(
                        "Bitte mindestens eine Mahlzeit auswählen.",
                        "Please select at least one meal.",
                    )
                )
            },
        },
        "selector": {
            "language": {"options": {"de": "Deutsch", "en": "English"}},
            "diet": {
                "options": {
                    "omnivore": pick(T("Alles", "Everything")),
                    "flexitarian": pick(T("Flexitarisch", "Flexitarian")),
                    "pescetarian": pick(T("Pescetarisch", "Pescetarian")),
                    "vegetarian": pick(T("Vegetarisch", "Vegetarian")),
                    "vegan": pick(T("Vegan", "Vegan")),
                }
            },
            "cooking_action": {
                "options": {
                    "next": pick(T("Nächster", "Next")),
                    "previous": pick(T("Voriger", "Previous")),
                    "first": pick(T("Erster", "First")),
                    "last": pick(T("Letzter", "Last")),
                }
            },
            "trigger_slot": {
                "options": {
                    "any": pick(T("Beliebige Mahlzeit", "Any meal")),
                    "breakfast": pick(T("Frühstück", "Breakfast")),
                    "lunch": pick(T("Mittagessen", "Lunch")),
                    "dinner": pick(T("Abendessen", "Dinner")),
                }
            },
            "cooking_result": {
                "options": {
                    "any": pick(T("Egal", "Any")),
                    "cooked": pick(T("Gekocht", "Cooked")),
                    "cancelled": pick(T("Abgebrochen", "Cancelled")),
                }
            },
            "condition_day": {
                "options": {
                    "today": pick(T("Heute", "Today")),
                    "tomorrow": pick(T("Morgen", "Tomorrow")),
                }
            },
            "slot": {
                "options": {
                    "breakfast": pick(T("Frühstück", "Breakfast")),
                    "lunch": pick(T("Mittagessen", "Lunch")),
                    "dinner": pick(T("Abendessen", "Dinner")),
                }
            },
        },
        "entity": {
            "calendar": {"meal_plan": {"name": pick(T("Essensplan", "Meal plan"))}},
            "todo": {
                "shopping_list": {"name": pick(T("Einkaufsliste", "Shopping list"))},
                "pantry": {"name": pick(T("Vorrat", "Pantry"))},
            },
            "timer_list": {
                "cooking_timers": {"name": pick(T("Kochtimer", "Cooking timers"))}
            },
            "sensor": {
                "cooking": {
                    "name": pick(T("Kochmodus", "Cooking mode")),
                    "state": {
                        "idle": pick(T("Inaktiv", "Idle")),
                        "cooking": pick(T("Kocht", "Cooking")),
                    },
                },
                "next_meal": {"name": pick(T("Nächste Mahlzeit", "Next meal"))},
                "expiring": {"name": pick(T("Bald ablaufend", "Expiring soon"))},
            },
        },
        "services": {
            name: {
                "name": pick(n),
                "description": pick(d),
                "fields": {
                    f: {"name": pick(v[0]), "description": pick(v[1])}
                    for f, v in flds.items()
                },
            }
            for name, (n, d, flds) in services.items()
        },
        "triggers": {
            name: {
                "name": pick(n),
                "description": pick(d),
                **(
                    {
                        "fields": {
                            f: {"name": pick(v[0]), "description": pick(v[1])}
                            for f, v in flds.items()
                        }
                    }
                    if flds
                    else {}
                ),
            }
            for name, (n, d, flds) in triggers.items()
        },
        "conditions": {
            name: {
                "name": pick(n),
                "description": pick(d),
                **(
                    {
                        "fields": {
                            f: {"name": pick(v[0]), "description": pick(v[1])}
                            for f, v in flds.items()
                        }
                    }
                    if flds
                    else {}
                ),
            }
            for name, (n, d, flds) in conditions.items()
        },
        "exceptions": {k: {"message": pick(v)} for k, v in exceptions.items()},
        "issues": {
            "ai_task_entity_missing": {
                "title": pick(
                    T(
                        "AI-Task-Entität für Gustl fehlt",
                        "AI task entity for Gustl is missing",
                    )
                ),
                "description": pick(
                    T(
                        "Die in Gustl gewählte AI-Task-Entität {entity_id} gibt es nicht mehr. Wähle in den Gustl-Optionen eine andere oder lass das Feld leer, um die bevorzugte Entität zu nutzen. Bis dahin plant Gustl ohne KI.",
                        "The AI task entity {entity_id} chosen in Gustl no longer exists. Choose another one in the Gustl options or leave the field empty to use the preferred entity. Until then Gustl plans without AI.",
                    )
                ),
            }
        },
    }
    return out


for lang in ("de", "en"):
    with open(OUT / f"{lang}.json", "w", encoding="utf-8") as f:
        json.dump(build(lang), f, ensure_ascii=False, indent=2)
        f.write("\n")
print("ok")
