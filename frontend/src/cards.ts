import { LitElement, css, html, nothing, type PropertyValues } from "lit";
import {
  addDays,
  call,
  errorText,
  formatSeconds,
  getOverview,
  isoDate,
  parseDate,
  remainingSeconds,
  subscribeChanges,
  subscribeTimers,
  today,
} from "./api";
import { dayLabel, formatDuration, localize } from "./i18n";
import { shared } from "./styles";
import type { HomeAssistant, Overview, Timer } from "./types";

interface CardConfig {
  type: string;
  title?: string;
  days?: number;
  chat?: boolean;
}

/** Shared plumbing: load the Gustl overview and keep it fresh. */
abstract class GustlCardBase extends LitElement {
  static properties = {
    hass: { attribute: false },
    _config: { state: true },
    _data: { state: true },
    _error: { state: true },
  };

  declare hass: HomeAssistant;
  declare _config: CardConfig;
  declare _data?: Overview;
  declare _error?: string;

  private _unsubscribe?: Promise<() => Promise<void>>;
  private _reloadHandle?: number;
  private _dayCheck?: number;
  /** The day the data was loaded for, "YYYY-MM-DD" in the Home Assistant time zone. */
  protected _loadedFor?: string;

  setConfig(config: CardConfig): void {
    if (!config) throw new Error("Invalid configuration");
    this._config = config;
  }

  protected get days(): number {
    return 1;
  }

  connectedCallback(): void {
    super.connectedCallback();
    if (this.hass && !this._unsubscribe) this._subscribe();
    // Reload after midnight, so a wall tablet does not show yesterday as "today".
    this._dayCheck = window.setInterval(() => {
      if (this.hass && this._loadedFor && isoDate(today(this.hass)) !== this._loadedFor) this.load();
    }, 60_000);
  }

  disconnectedCallback(): void {
    super.disconnectedCallback();
    window.clearInterval(this._dayCheck);
    this._unsubscribe?.then((unsub) => unsub()).catch(() => undefined);
    this._unsubscribe = undefined;
  }

  protected willUpdate(changed: PropertyValues): void {
    if (changed.has("hass") && this.hass && !this._unsubscribe && this.isConnected) {
      this._subscribe();
    }
  }

  private _subscribe(): void {
    this._unsubscribe = subscribeChanges(this.hass, () => {
      window.clearTimeout(this._reloadHandle);
      this._reloadHandle = window.setTimeout(() => this.load(), 150);
    });
    this._unsubscribe.catch((err) => (this._error = errorText(err)));
    this.load();
  }

  protected async load(): Promise<void> {
    try {
      const day = isoDate(today(this.hass));
      this._data = await getOverview(this.hass, day, this.days);
      this._loadedFor = day;
      this._error = undefined;
    } catch (err) {
      this._error = errorText(err);
    }
  }

  getCardSize(): number {
    return 3;
  }

  static styles = [
    shared,
    css`
      ha-card {
        padding: 16px;
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .header {
        font-size: 1.2em;
        font-weight: 500;
      }
      .day {
        display: grid;
        grid-template-columns: 110px 1fr;
        gap: 4px 8px;
      }
      .day + .day {
        border-top: 1px solid var(--divider-color);
        padding-top: 8px;
      }
      .day-title {
        font-weight: 500;
      }
      .day.today .day-title {
        color: var(--primary-color);
      }
      .meal {
        display: flex;
        gap: 6px;
      }
      .slot {
        color: var(--secondary-text-color);
        min-width: 90px;
      }
      .step {
        font-size: 1.3em;
        line-height: 1.35;
      }
      .progress {
        height: 4px;
        border-radius: 2px;
        background: var(--secondary-background-color);
        overflow: hidden;
      }
      .progress div {
        height: 100%;
        background: var(--primary-color);
      }
      .time {
        font-variant-numeric: tabular-nums;
        font-weight: 500;
      }
    `,
  ];
}

export class GustlMealPlanCard extends GustlCardBase {
  static getStubConfig() {
    return { days: 3 };
  }

  protected get days(): number {
    return Math.max(1, Math.min(14, this._config?.days ?? 3));
  }

  getCardSize(): number {
    return 1 + this.days;
  }

  protected render() {
    if (!this._config) return nothing;
    const t = localize(this.hass);
    const data = this._data;
    // Days of the loaded data, so titles and meals always match.
    const first = this._data ? parseDate(this._data.start_date) : today(this.hass);
    const todayKey = isoDate(today(this.hass));
    return html`<ha-card>
      <div class="header">${this._config.title ?? t("week")}</div>
      ${this._error ? html`<div class="error">${this._error}</div>` : nothing}
      ${data
        ? Array.from({ length: this.days }, (_, i) => {
            const day = addDays(first, i);
            const key = isoDate(day);
            const meals = data.meals.filter((m) => m.day === key);
            return html`<div class="day ${key === todayKey ? "today" : ""}">
              <div class="day-title">${dayLabel(this.hass, day, parseDate(todayKey))}</div>
              <div>
                ${meals.length
                  ? meals.map(
                      (m) => html`<div class="meal">
                        <span class="slot">${t(m.slot)}</span>
                        <span>${m.title}${m.leftovers_from ? ` (${t("leftovers")})` : ""}</span>
                      </div>`,
                    )
                  : html`<span class="muted">${t("nothing_planned")}</span>`}
              </div>
            </div>`;
          })
        : nothing}
    </ha-card>`;
  }
}

export class GustlCookingCard extends GustlCardBase {
  static properties = {
    ...GustlCardBase.properties,
    _timers: { state: true },
    _now: { state: true },
  };

  declare _timers: Timer[];
  declare _now: number;

  private _timerEntity?: string;
  private _unsubscribeTimers?: Promise<() => Promise<void>>;
  private _clock?: number;

  static getStubConfig() {
    return {};
  }

  constructor() {
    super();
    this._timers = [];
    this._now = Date.now();
  }

  connectedCallback(): void {
    super.connectedCallback();
    this._clock = window.setInterval(() => {
      if (this._timers.some((x) => x.status === "active")) this._now = Date.now();
    }, 1000);
  }

  disconnectedCallback(): void {
    super.disconnectedCallback();
    window.clearInterval(this._clock);
    this._unsubscribeTimers?.then((unsub) => unsub()).catch(() => undefined);
    this._unsubscribeTimers = undefined;
    this._timerEntity = undefined;
  }

  protected async load(): Promise<void> {
    await super.load();
    const entity = this._data?.entities.cooking_timers;
    if (entity && entity !== this._timerEntity) {
      this._timerEntity = entity;
      this._unsubscribeTimers = subscribeTimers(this.hass, entity, (list) => {
        this._timers = list;
        this._now = Date.now();
      });
    }
  }

  private _do(service: string, data: Record<string, unknown>, response = true) {
    call(this.hass, service, data, response).catch((err) => (this._error = errorText(err)));
  }

  protected render() {
    if (!this._config) return nothing;
    const t = localize(this.hass);
    const state = this._data?.cooking;
    const running = this._timers.filter((x) => x.status === "active" || x.status === "paused");
    const header = html`<div class="header">${this._config.title ?? t("cooking")}</div>`;
    if (!state?.active || !state.steps || !state.step) {
      const next = this._data?.meals.find((m) => m.recipe_id && m.status === "planned" && !m.leftovers_from);
      return html`<ha-card>
        ${header}
        ${this._error ? html`<div class="error">${this._error}</div>` : nothing}
        <div class="muted">${t("not_cooking")}</div>
        ${next
          ? html`<div class="row">
              <span class="grow">${t(next.slot)}: ${next.title}</span>
              <button class="primary" @click=${() => this._do("start_cooking", { date: next.day, slot: next.slot })}>
                <ha-icon icon="mdi:chef-hat"></ha-icon>${t("cook")}
              </button>
            </div>`
          : nothing}
      </ha-card>`;
    }
    const step = state.steps[state.step - 1];
    const total = state.total_steps ?? state.steps.length;
    return html`<ha-card>
      ${header}
      ${this._error ? html`<div class="error">${this._error}</div>` : nothing}
      <div class="row muted">
        <b class="grow">${state.recipe}</b>
        <span>${t("step_of", { n: state.step, total })}</span>
      </div>
      <div class="progress"><div style="width:${(100 * state.step) / (total || 1)}%"></div></div>
      <div class="step">${step.text}</div>
      ${running.map(
        (timer) => html`<div class="row">
          <ha-icon icon="mdi:timer-outline"></ha-icon>
          <span class="grow">${timer.name ?? ""}</span>
          <span class="time">${formatSeconds(remainingSeconds(timer, this._now))}</span>
        </div>`,
      )}
      <div class="row">
        <button
          title=${t("previous")}
          aria-label=${t("previous")}
          ?disabled=${state.step <= 1}
          @click=${() => this._do("cooking_step", { action: "previous" })}
        >
          <ha-icon icon="mdi:chevron-left"></ha-icon>
        </button>
        ${step.duration_s
          ? html`<button
              aria-label=${t("start_timer", { time: formatDuration(this.hass, step.duration_s) })}
              @click=${() => this._do("start_cooking_timer", {})}
            >
              <ha-icon icon="mdi:timer-play-outline"></ha-icon>${formatDuration(this.hass, step.duration_s)}
            </button>`
          : nothing}
        <span class="grow"></span>
        ${state.step < total
          ? html`<button class="primary" @click=${() => this._do("cooking_step", { action: "next" })}>
              ${t("next")}<ha-icon icon="mdi:chevron-right"></ha-icon>
            </button>`
          : html`<button class="primary" @click=${() => this._do("finish_cooking", { cooked: true }, false)}>
              <ha-icon icon="mdi:check"></ha-icon>${t("finish")}
            </button>`}
      </div>
    </ha-card>`;
  }
}

/** "What can I cook?" on a dashboard, e.g. a kitchen tablet. */
export class GustlAskCard extends GustlCardBase {
  static getStubConfig() {
    return { chat: true };
  }

  getCardSize(): number {
    return 6;
  }

  protected render() {
    if (!this._config) return nothing;
    const t = localize(this.hass);
    return html`<ha-card>
      <div class="header">${this._config.title ?? t("ask")}</div>
      ${this._error ? html`<div class="error">${this._error}</div>` : nothing}
      ${this._data
        ? html`<gustl-ask
            embedded
            .chat=${this._config.chat ?? true}
            .hass=${this.hass}
            .data=${this._data}
          ></gustl-ask>`
        : nothing}
    </ha-card>`;
  }
}
