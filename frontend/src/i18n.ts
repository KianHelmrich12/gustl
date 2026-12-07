import { daysBetween } from "./api";
import type { HomeAssistant } from "./types";

const de = {
  week: "Woche",
  recipes: "Rezepte",
  cooking: "Kochen",
  breakfast: "Frühstück",
  lunch: "Mittagessen",
  dinner: "Abendessen",
  previous_week: "Vorherige Woche",
  next_week: "Nächste Woche",
  today: "Heute",
  tomorrow: "Morgen",
  yesterday: "Gestern",
  plan_week: "Woche planen",
  wishes: "Wünsche (optional), z. B. „mehr Fisch, Freitag Pizza“",
  replan: "Geplante Mahlzeiten ersetzen",
  plan: "Planen",
  planning: "Plane …",
  shopping_list: "Einkaufsliste erzeugen",
  shopping_done: "Einkaufsliste erstellt: {n} Einträge",
  planned: "{n} Mahlzeiten geplant",
  unfilled: "{n} Mahlzeiten konnten nicht geplant werden.",
  add_meal: "Mahlzeit hinzufügen",
  choose_recipe: "Rezept wählen",
  or_free_text: "… oder Freitext",
  save: "Speichern",
  cancel: "Abbrechen",
  remove: "Entfernen",
  cook: "Kochen",
  leftovers: "Reste",
  cook_double: "doppelt",
  cooked: "gekocht",
  search: "Suchen",
  no_recipes: "Noch keine Rezepte. Importiere eins über eine URL, aus Text oder lege es selbst an.",
  import: "Importieren",
  import_hint: "Rezept-URL oder Rezepttext",
  importing: "Importiere …",
  new_recipe: "Neues Rezept",
  name: "Name",
  servings: "Portionen",
  ingredients: "Zutaten",
  ingredients_hint: "Eine Zutat pro Zeile, z. B. „200 g Mehl“",
  steps: "Zubereitung",
  steps_hint: "Ein Schritt pro Zeile",
  total_minutes: "Gesamtzeit (Minuten)",
  tags: "Schlagwörter (mit Komma getrennt)",
  delete: "Löschen",
  delete_confirm: "Rezept „{name}“ löschen?",
  back: "Zurück",
  minutes: "{n} Min.",
  hours: "{n} Std.",
  seconds: "{n} Sek.",
  source: "Quelle",
  start_cooking: "Kochen starten",
  not_cooking: "Gerade wird nichts gekocht.",
  todays_meals: "Heute geplant",
  step_of: "Schritt {n} von {total}",
  previous: "Zurück",
  next: "Weiter",
  start_timer: "Timer {time}",
  finish: "Fertig",
  stop: "Abbrechen",
  timers: "Timer",
  expiring: "Bald ablaufend",
  ago_never: "noch nie gekocht",
  error: "Fehler",
  next_meal: "Nächste Mahlzeit",
  nothing_planned: "Nichts geplant",
  card_days: "Tage",
  ask: "Was koche ich?",
  shopping: "Einkaufen",
  ask_placeholder: "Frag die KI, z. B. „Was kann ich mit Zucchini und Feta kochen?“",
  send: "Fragen",
  thinking: "Denke nach …",
  chat_hint: "Antwortet über den Assistenten deiner bevorzugten Assist-Pipeline (Einstellungen → Sprachassistenten). Damit er Gustls Rezepte, Plan, Vorrat und Einkaufsliste kennt, wähle beim Assistenten unter „KI-Tools“ die „Gerätesteuerung“.",
  assistant: "Assistent",
  new_chat: "Neues Gespräch",
  suggestions: "Vorschläge",
  suggest: "Vorschläge holen",
  use_pantry: "aus dem Vorrat",
  at_hand: "Was da ist (leer = Vorrat)",
  at_hand_used: "Vorhanden",
  from_recipes: "Aus deinen Rezepten",
  ideas: "Neue Ideen",
  no_suggestions: "Keine passenden Rezepte gefunden.",
  no_ai_ideas: "Für neue Ideen eine AI-Task-Entität einrichten.",
  uses: "nutzt",
  missing: "fehlt",
  nothing_missing: "alles da",
  add_missing: "Fehlendes einkaufen",
  save_recipe: "Als Rezept speichern",
  plan_today: "Heute planen",
  added: "{n} Einträge auf die Einkaufsliste gesetzt",
  saved: "Rezept gespeichert",
  show_recipe: "Rezept anzeigen",
  shopping_empty: "Die Einkaufsliste ist leer.",
  add_item: "Eintrag hinzufügen, z. B. „2 l Milch“",
  add: "Hinzufügen",
  clear_done: "Erledigte entfernen",
  done_items: "Erledigt",
  prompt_today: "Was kann ich heute kochen?",
  prompt_tomorrow: "Was fehlt für morgen?",
  prompt_quick: "Plane etwas Schnelles für heute",
  chat_empty: "Frag nach Rezepten, deinem Plan oder der Einkaufsliste – tippe eine Frage, wähle ein Beispiel oder sprich mit dem Mikrofon.",
  chat_how: "So funktioniert der Chat",
  builtin_agent_hint: "Der eingebaute Assistent von Home Assistant versteht nur feste Befehle wie „Setze Milch auf die Einkaufsliste“. Für Fragen zu Rezepten und Plan wähle einen Assistenten mit KI (Einstellungen → Sprachassistenten).",
  voice: "Sprechen",
  voice_hint: "Tipp aufs Mikrofon und sprich, z. B. „Was kann ich heute kochen?“",
  close: "Schließen",
  sections: "Bereiche",
  week_empty: "Für diese Woche ist noch nichts geplant.",
  week_empty_hint: "Lass Gustl die Woche aus deinen Rezepten planen oder tippe bei einem Tag auf „+“.",
  recipes_first: "Lege zuerst ein paar Rezepte an – dann kann Gustl die Woche für dich planen.",
  add_recipe: "Rezept hinzufügen",
  get_ideas: "Ideen holen",
  picker_search: "Rezept suchen oder Gericht eintippen",
  use_text: "„{text}“ eintragen",
  no_match: "Kein Rezept gefunden.",
  shopping_from_plan: "Aus dem Plan erzeugen",
  shopping_empty_hint: "Trag selbst etwas ein oder lass Gustl die Zutaten der geplanten Mahlzeiten der nächsten 7 Tage eintragen.",
  cook_hint: "Starte eine geplante Mahlzeit oder wähle ein Rezept und tippe auf „Kochen starten“.",
  choose_recipe_to_cook: "Rezept auswählen",
  pause: "Pausieren",
  resume: "Fortsetzen",
  cancel_timer: "Timer abbrechen",
  fewer_servings: "Weniger Portionen",
  more_servings: "Mehr Portionen",
  aisle_produce: "Obst & Gemüse",
  aisle_bakery: "Brot & Backwaren",
  aisle_dairy: "Milchprodukte & Eier",
  aisle_meat_fish: "Fleisch & Fisch",
  aisle_frozen: "Tiefkühl",
  aisle_dry_goods: "Nudeln, Reis & Mehl",
  aisle_spices: "Gewürze & Öl",
  aisle_canned: "Konserven",
  aisle_beverages: "Getränke",
  aisle_household: "Haushalt",
  aisle_other: "Sonstiges",
};

const en: typeof de = {
  week: "Week",
  recipes: "Recipes",
  cooking: "Cooking",
  breakfast: "Breakfast",
  lunch: "Lunch",
  dinner: "Dinner",
  previous_week: "Previous week",
  next_week: "Next week",
  today: "Today",
  tomorrow: "Tomorrow",
  yesterday: "Yesterday",
  plan_week: "Plan week",
  wishes: 'Wishes (optional), e.g. "more fish, pizza on Friday"',
  replan: "Replace planned meals",
  plan: "Plan",
  planning: "Planning …",
  shopping_list: "Generate shopping list",
  shopping_done: "Shopping list created: {n} items",
  planned: "{n} meals planned",
  unfilled: "{n} meals could not be planned.",
  add_meal: "Add meal",
  choose_recipe: "Choose recipe",
  or_free_text: "… or free text",
  save: "Save",
  cancel: "Cancel",
  remove: "Remove",
  cook: "Cook",
  leftovers: "Leftovers",
  cook_double: "double",
  cooked: "cooked",
  search: "Search",
  no_recipes: "No recipes yet. Import one from a URL or text, or create it yourself.",
  import: "Import",
  import_hint: "Recipe URL or recipe text",
  importing: "Importing …",
  new_recipe: "New recipe",
  name: "Name",
  servings: "Servings",
  ingredients: "Ingredients",
  ingredients_hint: 'One ingredient per line, e.g. "200 g flour"',
  steps: "Preparation",
  steps_hint: "One step per line",
  total_minutes: "Total time (minutes)",
  tags: "Tags (comma separated)",
  delete: "Delete",
  delete_confirm: 'Delete the recipe "{name}"?',
  back: "Back",
  minutes: "{n} min",
  hours: "{n} h",
  seconds: "{n} s",
  source: "Source",
  start_cooking: "Start cooking",
  not_cooking: "Nothing is being cooked.",
  todays_meals: "Planned today",
  step_of: "Step {n} of {total}",
  previous: "Back",
  next: "Next",
  start_timer: "Timer {time}",
  finish: "Done",
  stop: "Cancel",
  timers: "Timers",
  expiring: "Expiring soon",
  ago_never: "never cooked",
  error: "Error",
  next_meal: "Next meal",
  nothing_planned: "Nothing planned",
  card_days: "Days",
  ask: "What to cook?",
  shopping: "Shopping",
  ask_placeholder: 'Ask the AI, e.g. "What can I cook with zucchini and feta?"',
  send: "Ask",
  thinking: "Thinking …",
  chat_hint: "Answered by the agent of your preferred Assist pipeline (Settings → Voice assistants). For it to know Gustl's recipes, plan, pantry and shopping list, select \"Device control\" under \"AI tools\" for that agent.",
  assistant: "Assistant",
  new_chat: "New conversation",
  suggestions: "Suggestions",
  suggest: "Get suggestions",
  use_pantry: "from the pantry",
  at_hand: "What you have (empty = pantry)",
  at_hand_used: "On hand",
  from_recipes: "From your recipes",
  ideas: "New ideas",
  no_suggestions: "No matching recipes found.",
  no_ai_ideas: "Set up an AI task entity for new ideas.",
  uses: "uses",
  missing: "missing",
  nothing_missing: "nothing missing",
  add_missing: "Buy what is missing",
  save_recipe: "Save as recipe",
  plan_today: "Plan for today",
  added: "{n} items added to the shopping list",
  saved: "Recipe saved",
  show_recipe: "Show recipe",
  shopping_empty: "The shopping list is empty.",
  add_item: 'Add an item, e.g. "2 l milk"',
  add: "Add",
  clear_done: "Remove checked items",
  done_items: "Done",
  prompt_today: "What can I cook today?",
  prompt_tomorrow: "What is missing for tomorrow?",
  prompt_quick: "Plan something quick for today",
  chat_empty: "Ask about recipes, your plan or the shopping list – type a question, pick an example or speak with the microphone.",
  chat_how: "How the chat works",
  builtin_agent_hint: "Home Assistant's built-in assistant only understands fixed commands such as \"Add milk to my shopping list\". For questions about recipes and the plan, choose an assistant with AI (Settings → Voice assistants).",
  voice: "Speak",
  voice_hint: 'Tap the microphone and speak, e.g. "What can I cook today?"',
  close: "Close",
  sections: "Sections",
  week_empty: "Nothing is planned for this week yet.",
  week_empty_hint: 'Let Gustl plan the week from your recipes or tap "+" on a day.',
  recipes_first: "Add a few recipes first – then Gustl can plan the week for you.",
  add_recipe: "Add recipe",
  get_ideas: "Get ideas",
  picker_search: "Search a recipe or type a dish",
  use_text: 'Enter "{text}"',
  no_match: "No recipe found.",
  shopping_from_plan: "Create from the plan",
  shopping_empty_hint: "Add something yourself or let Gustl add the ingredients of the meals planned for the next 7 days.",
  cook_hint: 'Start a planned meal or choose a recipe and tap "Start cooking".',
  choose_recipe_to_cook: "Choose a recipe",
  pause: "Pause",
  resume: "Resume",
  cancel_timer: "Cancel timer",
  fewer_servings: "Fewer servings",
  more_servings: "More servings",
  aisle_produce: "Fruit & vegetables",
  aisle_bakery: "Bread & bakery",
  aisle_dairy: "Dairy & eggs",
  aisle_meat_fish: "Meat & fish",
  aisle_frozen: "Frozen",
  aisle_dry_goods: "Pasta, rice & flour",
  aisle_spices: "Spices & oil",
  aisle_canned: "Canned food",
  aisle_beverages: "Drinks",
  aisle_household: "Household",
  aisle_other: "Other",
};

export type Key = keyof typeof de;

/** The language for dates and times: the user's format setting, else the UI language. */
function formatLanguage(hass: HomeAssistant | undefined): string {
  return hass?.locale?.language || hass?.language || "en";
}

export function localize(hass: HomeAssistant | undefined) {
  const strings = hass?.language?.startsWith("de") ? de : en;
  return (key: Key, values: Record<string, string | number> = {}): string =>
    strings[key].replace(/\{(\w+)\}/g, (_, name: string) =>
      String(values[name] ?? ""),
    );
}

/** Weekday with day and month: "Mo., 7.12." / "Monday, 12/7". */
export function weekday(hass: HomeAssistant, date: Date, style: "short" | "long" = "short") {
  return date.toLocaleDateString(formatLanguage(hass), {
    weekday: style,
    day: "numeric",
    month: "numeric",
  });
}

/** "Heute", "Morgen", "Gestern", else the weekday with date. */
export function dayLabel(
  hass: HomeAssistant,
  date: Date,
  today: Date,
  style: "short" | "long" = "short",
): string {
  const t = localize(hass);
  const offset = daysBetween(today, date);
  if (offset === 0) return t("today");
  if (offset === 1) return t("tomorrow");
  if (offset === -1) return t("yesterday");
  return weekday(hass, date, style);
}

/** A recipe time in minutes, readable at a glance: "45 Min.", "1 Std. 30 Min.". */
export function formatMinutes(hass: HomeAssistant | undefined, minutes: number): string {
  return formatDuration(hass, minutes * 60);
}

/** A fixed length such as a step timer: "9 Min.", "1 Min. 30 Sek.", "2 Std.". */
export function formatDuration(hass: HomeAssistant | undefined, seconds: number): string {
  const t = localize(hass);
  const total = Math.max(0, Math.round(seconds));
  const h = Math.floor(total / 3600);
  const m = Math.floor((total % 3600) / 60);
  const s = total % 60;
  const parts: string[] = [];
  if (h) parts.push(t("hours", { n: h }));
  if (m) parts.push(t("minutes", { n: m }));
  // Seconds only matter for short timers.
  if (s && !h) parts.push(t("seconds", { n: s }));
  return parts.join(" ") || t("minutes", { n: 0 });
}

/** A slot time "18:30" from the settings in the user's format: "18:30" / "6:30 PM". */
export function formatClock(hass: HomeAssistant, value: string): string {
  const [h, m] = value.split(":").map(Number);
  if (Number.isNaN(h) || Number.isNaN(m)) return value;
  return new Date(2000, 0, 1, h, m).toLocaleTimeString(formatLanguage(hass), {
    hour: "numeric",
    minute: "2-digit",
  });
}

/** A date such as a best-before day: relative when close, else weekday and date. */
export function formatDue(hass: HomeAssistant, date: Date, today: Date): string {
  const offset = daysBetween(today, date);
  if (Math.abs(offset) <= 1) return dayLabel(hass, date, today).toLocaleLowerCase(formatLanguage(hass));
  if (offset > 1 && offset < 7) return weekday(hass, date);
  return date.toLocaleDateString(formatLanguage(hass), { day: "numeric", month: "numeric", year: "numeric" });
}
