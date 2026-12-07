import type { HomeAssistant, Overview, Recipe, Timer } from "./types";

export const DOMAIN = "gustl";

export function isoDate(date: Date): string {
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
}

export function addDays(date: Date, days: number): Date {
  const result = new Date(date);
  result.setDate(result.getDate() + days);
  return result;
}

export function parseDate(value: string): Date {
  const [y, m, d] = value.split("-").map(Number);
  return new Date(y, m - 1, d);
}

export const getOverview = (hass: HomeAssistant, start: string, days = 7) =>
  hass.callWS<Overview>({ type: "gustl/overview", start_date: start, days });

export const getRecipe = (hass: HomeAssistant, id: string, servings?: number) =>
  hass.callWS<Recipe>({
    type: "gustl/recipe",
    recipe_id: id,
    ...(servings ? { servings } : {}),
  });

/** Call a Gustl action and return its response. */
export async function call<T = unknown>(
  hass: HomeAssistant,
  service: string,
  data: Record<string, unknown> = {},
  withResponse = true,
): Promise<T> {
  const result = await hass.callService(
    DOMAIN,
    service,
    data,
    undefined,
    false,
    withResponse,
  );
  return result?.response as T;
}

/** Re-run ``callback`` whenever Gustl data changes. */
export function subscribeChanges(
  hass: HomeAssistant,
  callback: (what: string) => void,
): Promise<() => Promise<void>> {
  return hass.connection.subscribeMessage<{ changed: string }>(
    (message) => callback(message.changed),
    { type: "gustl/subscribe" },
  );
}

type TimerMessage =
  | { type: "timers"; timers: Timer[] }
  | { type: "change"; event_type: string; timer: Timer };

/** Keep a live list of timers of a timer list entity. */
export function subscribeTimers(
  hass: HomeAssistant,
  entityId: string,
  callback: (timers: Timer[]) => void,
): Promise<() => Promise<void>> {
  let timers: Timer[] = [];
  return hass.connection.subscribeMessage<TimerMessage>(
    (message) => {
      if (message.type === "timers") {
        timers = message.timers;
      } else if (message.event_type === "removed") {
        timers = timers.filter((t) => t.timer_id !== message.timer.timer_id);
      } else {
        timers = [
          ...timers.filter((t) => t.timer_id !== message.timer.timer_id),
          message.timer,
        ];
      }
      callback(timers);
    },
    { type: "timer_list/item/subscribe", entity_id: entityId },
  );
}

export function remainingSeconds(timer: Timer, now = Date.now()): number {
  if (timer.status === "active" && timer.finishes_at) {
    return Math.max(0, (Date.parse(timer.finishes_at) - now) / 1000);
  }
  if (timer.status === "paused" && timer.paused_remaining !== null) {
    return timer.paused_remaining;
  }
  return 0;
}

export function formatSeconds(seconds: number): string {
  const s = Math.ceil(seconds);
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const sec = s % 60;
  const mm = String(m).padStart(h ? 2 : 1, "0");
  return `${h ? `${h}:` : ""}${mm}:${String(sec).padStart(2, "0")}`;
}

export function errorText(err: unknown): string {
  if (err && typeof err === "object" && "message" in err) {
    return String((err as { message: unknown }).message);
  }
  return String(err);
}
