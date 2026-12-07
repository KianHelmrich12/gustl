// Minimal typings of the Home Assistant frontend objects Gustl uses.

export interface HassEntity {
  entity_id: string;
  state: string;
  attributes: Record<string, unknown>;
}

/** The bridge to the Home Assistant Companion app, if the frontend runs in it. */
export interface ExternalMessaging {
  config?: { hasAssist?: boolean };
  fireMessage(message: { type: string; payload?: Record<string, unknown> }): void;
}

export interface HomeAssistant {
  language: string;
  /** The user's language and formats; `language` alone is the UI language. */
  locale?: { language: string };
  auth?: { external?: ExternalMessaging };
  config?: { components: string[]; time_zone?: string };
  states: Record<string, HassEntity>;
  connection: {
    subscribeMessage<T>(
      callback: (message: T) => void,
      message: Record<string, unknown>,
    ): Promise<() => Promise<void>>;
  };
  callWS<T>(message: Record<string, unknown>): Promise<T>;
  callService(
    domain: string,
    service: string,
    data?: Record<string, unknown>,
    target?: Record<string, unknown>,
    notifyOnError?: boolean,
    returnResponse?: boolean,
  ): Promise<{ response?: unknown }>;
}

export type Slot = "breakfast" | "lunch" | "dinner";

export interface RecipeSummary {
  id: string;
  name: string;
  servings: number;
  total_minutes: number | null;
  tags: string[];
  image_url: string | null;
}

export interface Step {
  text: string;
  group?: string | null;
  duration_s: number | null;
  temperature_c: number | null;
  timer_id?: string | null;
}

export interface Recipe extends RecipeSummary {
  description: string | null;
  servings_shown: number;
  ingredients_text: string[];
  steps: Step[];
  prep_minutes: number | null;
  cook_minutes: number | null;
  notes: string | null;
  source: { origin: string; url: string | null; name: string | null };
}

export interface Meal {
  uid: string;
  day: string;
  slot: Slot;
  title: string;
  recipe_id: string | null;
  servings: number | null;
  leftovers_from: string | null;
  cook_double: boolean;
  note: string | null;
  status: "planned" | "cooked" | "skipped";
}

export interface CookingState {
  active: boolean;
  recipe_id?: string;
  recipe?: string;
  servings?: number;
  step?: number;
  total_steps?: number;
  ingredients?: string[];
  steps?: Step[];
}

export interface Overview {
  settings: {
    language: string;
    household_size: number;
    slots: Slot[];
    slot_times: Record<Slot, string>;
    diet: string;
  };
  entities: Record<string, string>;
  recipes: RecipeSummary[];
  start_date: string;
  end_date: string;
  meals: Meal[];
  expiring: { summary: string; due: string | null }[];
  cooking: CookingState;
  shopping: ShoppingEntry[];
  aisles: string[];
}

export interface ShoppingEntry {
  uid: string;
  summary: string;
  aisle: string;
  done: boolean;
  sources: string[];
}

export interface RecipeSuggestion {
  recipe: string;
  recipe_id: string;
  total_minutes: number | null;
  image_url: string | null;
  uses: string[];
  missing: string[];
}

export interface MealIdea {
  name: string;
  description: string | null;
  servings: number;
  total_minutes: number | null;
  ingredients: string[];
  steps: string[];
  tags: string[];
  uses: string[];
  missing: string[];
}

export interface Suggestions {
  available: string[];
  recipes: RecipeSuggestion[];
  ideas: MealIdea[];
}

export interface Timer {
  timer_id: string;
  name: string | null;
  status: "active" | "paused" | "finished" | "cancelled";
  total_duration: number;
  finishes_at: string | null;
  paused_remaining: number | null;
  remaining: number;
}
