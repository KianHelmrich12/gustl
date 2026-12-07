import { LitElement, css, html, nothing, type PropertyValues } from "lit";
import {
  addDays,
  call,
  errorText,
  formatSeconds,
  getOverview,
  getRecipe,
  isoDate,
  parseDate,
  remainingSeconds,
  subscribeChanges,
  subscribeTimers,
} from "./api";
import { localize, weekday } from "./i18n";
import { shared } from "./styles";
import type {
  HomeAssistant,
  Meal,
  Overview,
  Recipe,
  Slot,
  Timer,
} from "./types";

type Tab = "week" | "recipes" | "ask" | "shopping" | "cooking";

const TAB_ICONS: Record<Exclude<Tab, "cooking">, string> = {
  week: "mdi:calendar-week",
  recipes: "mdi:book-open-variant",
  ask: "mdi:chat-question-outline",
  shopping: "mdi:cart-outline",
};

interface PickerState {
  day: string;
  slot: Slot;
  filter: string;
  title: string;
}

interface Draft {
  name: string;
  servings: number;
  ingredients: string;
  steps: string;
  total_minutes: string;
  tags: string;
}

const emptyDraft = (servings: number): Draft => ({
  name: "",
  servings,
  ingredients: "",
  steps: "",
  total_minutes: "",
  tags: "",
});

export class GustlPanel extends LitElement {
  static properties = {
    hass: { attribute: false },
    narrow: { type: Boolean },
    _tab: { state: true },
    _start: { state: true },
    _data: { state: true },
    _recipe: { state: true },
    _servings: { state: true },
    _query: { state: true },
    _picker: { state: true },
    _draft: { state: true },
    _importText: { state: true },
    _wishes: { state: true },
    _replan: { state: true },
    _showPlan: { state: true },
    _busy: { state: true },
    _message: { state: true },
    _error: { state: true },
    _timers: { state: true },
    _now: { state: true },
  };

  declare hass: HomeAssistant;
  declare narrow: boolean;
  declare _tab: Tab;
  declare _start: Date;
  declare _data?: Overview;
  declare _recipe?: Recipe;
  declare _servings?: number;
  declare _query: string;
  declare _picker?: PickerState;
  declare _draft?: Draft;
  declare _importText: string;
  declare _wishes: string;
  declare _replan: boolean;
  declare _showPlan: boolean;
  declare _busy: boolean;
  declare _message?: string;
  declare _error?: string;
  declare _timers: Timer[];
  declare _now: number;

  private _unsubscribe?: Promise<() => Promise<void>>;
  private _unsubscribeTimers?: Promise<() => Promise<void>>;
  private _timerEntity?: string;
  private _reloadHandle?: number;
  private _clock?: number;

  constructor() {
    super();
    this._tab = "week";
    this._start = new Date();
    this._start.setHours(0, 0, 0, 0);
    this._query = "";
    this._importText = "";
    this._wishes = "";
    this._replan = false;
    this._showPlan = false;
    this._busy = false;
    this._timers = [];
    this._now = Date.now();
  }

  private _onKey = (e: KeyboardEvent) => {
    if (e.key === "Escape" && this._picker) this._picker = undefined;
  };

  connectedCallback(): void {
    super.connectedCallback();
    window.addEventListener("keydown", this._onKey);
    this._clock = window.setInterval(() => {
      if (this._timers.some((t) => t.status === "active")) this._now = Date.now();
    }, 1000);
    if (this.hass) this._subscribe();
  }

  disconnectedCallback(): void {
    super.disconnectedCallback();
    window.removeEventListener("keydown", this._onKey);
    window.clearInterval(this._clock);
    this._unsubscribe?.then((unsub) => unsub()).catch(() => undefined);
    this._unsubscribeTimers?.then((unsub) => unsub()).catch(() => undefined);
    this._unsubscribe = undefined;
    this._unsubscribeTimers = undefined;
    this._timerEntity = undefined;
  }

  protected willUpdate(changed: PropertyValues): void {
    if (changed.has("hass") && this.hass && !this._unsubscribe) {
      this._subscribe();
    }
  }

  private _subscribe(): void {
    this._unsubscribe = subscribeChanges(this.hass, () => this._scheduleReload());
    this._unsubscribe.catch((err) => (this._error = errorText(err)));
    this._load();
  }

  private _scheduleReload(): void {
    window.clearTimeout(this._reloadHandle);
    this._reloadHandle = window.setTimeout(() => this._load(), 150);
  }

  private async _load(): Promise<void> {
    try {
      this._data = await getOverview(this.hass, isoDate(this._start), 7);
      this._error = undefined;
      const timers = this._data.entities.cooking_timers;
      if (timers && timers !== this._timerEntity) {
        this._timerEntity = timers;
        this._unsubscribeTimers = subscribeTimers(this.hass, timers, (list) => {
          this._timers = list;
          this._now = Date.now();
        });
      }
      if (this._recipe) await this._openRecipe(this._recipe.id, this._servings);
    } catch (err) {
      this._error = errorText(err);
    }
  }

  private async _run(action: () => Promise<unknown>, message?: string) {
    this._busy = true;
    this._error = undefined;
    this._message = undefined;
    try {
      await action();
      if (message) this._message = message;
    } catch (err) {
      this._error = errorText(err);
    } finally {
      this._busy = false;
    }
  }

  private _onOpenRecipe = (e: CustomEvent<string>) => {
    this._tab = "recipes";
    this._run(() => this._openRecipe(e.detail));
  };

  // ----- rendering -------------------------------------------------------

  protected render() {
    const t = localize(this.hass);
    const cooking = this._data?.cooking.active;
    return html`
      <div class="toolbar">
        <ha-menu-button .hass=${this.hass} .narrow=${this.narrow}></ha-menu-button>
        <div class="title">Gustl</div>
        <nav>
          ${(["week", "recipes", "ask", "shopping", "cooking"] as Tab[]).map(
            (tab) => html`<button
              class="tab ${this._tab === tab ? "active" : ""}"
              @click=${() => (this._tab = tab)}
            >
              <ha-icon
                icon=${tab === "cooking" ? (cooking ? "mdi:pot-steam" : "mdi:chef-hat") : TAB_ICONS[tab]}
              ></ha-icon>
              <span>${t(tab)}</span>
            </button>`,
          )}
        </nav>
      </div>
      <main>
        ${this._error ? html`<div class="banner error">${this._error}</div>` : nothing}
        ${this._message ? html`<div class="banner">${this._message}</div>` : nothing}
        ${!this._data
          ? html`<p class="muted">…</p>`
          : this._tab === "week"
            ? this._renderWeek(this._data)
            : this._tab === "recipes"
              ? this._renderRecipes(this._data)
              : this._tab === "ask"
                ? html`<gustl-ask
                    .hass=${this.hass}
                    .data=${this._data}
                    @gustl-open-recipe=${this._onOpenRecipe}
                  ></gustl-ask>`
                : this._tab === "shopping"
                  ? html`<gustl-shopping .hass=${this.hass} .data=${this._data}></gustl-shopping>`
                  : this._renderCooking(this._data)}
      </main>
      ${this._picker && this._data ? this._renderPicker(this._data, this._picker) : nothing}
    `;
  }

  // ----- week ------------------------------------------------------------

  private _renderWeek(data: Overview) {
    const t = localize(this.hass);
    const days = Array.from({ length: 7 }, (_, i) => addDays(this._start, i));
    const today = isoDate(new Date());
    const meals = new Map(data.meals.map((m) => [`${m.day}|${m.slot}`, m]));
    return html`
      <div class="row actions">
        <button class="flat" title=${t("previous_week")} @click=${() => this._shift(-7)}>
          <ha-icon icon="mdi:chevron-left"></ha-icon>
        </button>
        <button @click=${() => this._shift(0)}>${t("today")}</button>
        <button class="flat" title=${t("next_week")} @click=${() => this._shift(7)}>
          <ha-icon icon="mdi:chevron-right"></ha-icon>
        </button>
        <span class="grow"></span>
        <button ?disabled=${this._busy} @click=${() => (this._showPlan = !this._showPlan)}>
          <ha-icon icon="mdi:calendar-star"></ha-icon>${t("plan_week")}
        </button>
        <button ?disabled=${this._busy} @click=${this._generateShopping}>
          <ha-icon icon="mdi:cart-plus"></ha-icon>${t("shopping_list")}
        </button>
      </div>
      ${this._showPlan
        ? html`<div class="card row plan">
            <input
              class="grow"
              .value=${this._wishes}
              placeholder=${t("wishes")}
              @input=${(e: Event) => (this._wishes = (e.target as HTMLInputElement).value)}
            />
            <label class="row">
              <input
                type="checkbox"
                .checked=${this._replan}
                @change=${(e: Event) =>
                  (this._replan = (e.target as HTMLInputElement).checked)}
              />${t("replan")}
            </label>
            <button class="primary" ?disabled=${this._busy} @click=${this._planWeek}>
              ${this._busy ? t("planning") : t("plan")}
            </button>
          </div>`
        : nothing}
      ${data.expiring.length
        ? html`<div class="card expiring">
            <ha-icon icon="mdi:calendar-alert"></ha-icon>
            <b>${t("expiring")}:</b>
            ${data.expiring
              .map((i) => (i.due ? `${i.summary} (${parseDate(i.due).toLocaleDateString(this.hass.language)})` : i.summary))
              .join(", ")}
          </div>`
        : nothing}
      <div class="week">
        ${days.map((day) => {
          const key = isoDate(day);
          return html`<div class="day card ${key === today ? "today" : ""}">
            <div class="day-title">${weekday(this.hass, day, "long")}</div>
            ${this._slotsFor(data, key).map((slot) =>
              this._renderSlot(key, slot, meals.get(`${key}|${slot}`)),
            )}
          </div>`;
        })}
      </div>
    `;
  }

  /** Configured slots plus any slot that has a meal on that day, in day order. */
  private _slotsFor(data: Overview, day: string): Slot[] {
    const used = new Set<Slot>(data.settings.slots);
    for (const meal of data.meals) if (meal.day === day) used.add(meal.slot);
    return (["breakfast", "lunch", "dinner"] as Slot[]).filter((s) => used.has(s));
  }

  private _renderSlot(day: string, slot: Slot, meal?: Meal) {
    const t = localize(this.hass);
    if (!meal) {
      return html`<button
        class="slot empty"
        @click=${() => (this._picker = { day, slot, filter: "", title: "" })}
      >
        <span class="muted">${t(slot)}</span>
        <ha-icon icon="mdi:plus"></ha-icon>
      </button>`;
    }
    return html`<div class="slot ${meal.status}">
      <div class="muted small">${t(slot)}</div>
      <div class="meal-title">
        ${meal.recipe_id
          ? html`<a href="#" @click=${(e: Event) => {
              e.preventDefault();
              this._tab = "recipes";
              this._openRecipe(meal.recipe_id!);
            }}>${meal.title}</a>`
          : meal.title}
      </div>
      <div class="row small">
        ${meal.leftovers_from ? html`<span class="chip">${t("leftovers")}</span>` : nothing}
        ${meal.cook_double ? html`<span class="chip">${t("cook_double")}</span>` : nothing}
        ${meal.status === "cooked" ? html`<span class="chip">${t("cooked")}</span>` : nothing}
        <span class="grow"></span>
        ${meal.recipe_id && meal.status === "planned" && !meal.leftovers_from
          ? html`<button class="flat" title=${t("cook")} @click=${() =>
              this._startCooking({ date: day, slot })}>
              <ha-icon icon="mdi:chef-hat"></ha-icon>
            </button>`
          : nothing}
        <button class="flat" title=${t("remove")} @click=${() =>
          this._run(() => call(this.hass, "clear_meal", { date: day, slot }, false))}>
          <ha-icon icon="mdi:close"></ha-icon>
        </button>
      </div>
    </div>`;
  }

  private _renderPicker(data: Overview, picker: PickerState) {
    const t = localize(this.hass);
    const filter = picker.filter.toLocaleLowerCase();
    const recipes = data.recipes.filter((r) => r.name.toLocaleLowerCase().includes(filter));
    const close = () => (this._picker = undefined);
    const set = (extra: Record<string, unknown>) =>
      this._run(async () => {
        await call(this.hass, "set_meal", { date: picker.day, slot: picker.slot, ...extra });
        close();
      });
    return html`<div class="backdrop" @click=${close}>
      <div class="dialog card" role="dialog" aria-modal="true" @click=${(e: Event) => e.stopPropagation()}>
        <h3>${weekday(this.hass, parseDate(picker.day), "long")} · ${t(picker.slot)}</h3>
        <input
          class="full"
          placeholder=${t("search")}
          .value=${picker.filter}
          @input=${(e: Event) =>
            (this._picker = { ...picker, filter: (e.target as HTMLInputElement).value })}
        />
        <div class="picker-list">
          ${recipes.map(
            (r) => html`<button class="flat item" @click=${() => set({ recipe_id: r.id })}>
              <span class="grow">${r.name}</span>
              ${r.total_minutes ? html`<span class="muted">${t("minutes", { n: r.total_minutes })}</span>` : nothing}
            </button>`,
          )}
        </div>
        <div class="row">
          <input
            class="grow"
            placeholder=${t("or_free_text")}
            .value=${picker.title}
            @input=${(e: Event) =>
              (this._picker = { ...picker, title: (e.target as HTMLInputElement).value })}
          />
          <button
            class="primary"
            ?disabled=${!picker.title.trim()}
            @click=${() => set({ title: picker.title.trim() })}
          >
            ${t("save")}
          </button>
        </div>
        <div class="row end"><button @click=${close}>${t("cancel")}</button></div>
      </div>
    </div>`;
  }

  private _shift(days: number) {
    if (days === 0) {
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      this._start = today;
    } else {
      this._start = addDays(this._start, days);
    }
    this._load();
  }

  private _planWeek = () => {
    const t = localize(this.hass);
    this._run(async () => {
      const result = await call<{ meals: unknown[]; unfilled: unknown[] }>(
        this.hass,
        "generate_plan",
        {
          start_date: isoDate(this._start),
          days: 7,
          overwrite: this._replan,
          ...(this._wishes.trim() ? { wishes: this._wishes.trim() } : {}),
        },
      );
      this._showPlan = false;
      this._message =
        t("planned", { n: result.meals.length }) +
        (result.unfilled.length ? " " + t("unfilled", { n: result.unfilled.length }) : "");
    });
  };

  private _generateShopping = () => {
    const t = localize(this.hass);
    this._run(async () => {
      const result = await call<{ items: unknown[] }>(this.hass, "generate_shopping_list", {
        start_date: isoDate(this._start),
        end_date: isoDate(addDays(this._start, 6)),
      });
      this._message = t("shopping_done", { n: result.items.length });
    });
  };

  // ----- recipes ---------------------------------------------------------

  private _renderRecipes(data: Overview) {
    if (this._recipe) return this._renderRecipe(this._recipe);
    if (this._draft) return this._renderDraft(this._draft);
    const t = localize(this.hass);
    const query = this._query.toLocaleLowerCase();
    const recipes = data.recipes.filter(
      (r) =>
        r.name.toLocaleLowerCase().includes(query) ||
        r.tags.some((tag) => tag.toLocaleLowerCase().includes(query)),
    );
    return html`
      <div class="card import">
        <div class="row">
          <textarea
            class="grow import-text"
            rows="1"
            placeholder=${t("import_hint")}
            .value=${this._importText}
            @input=${(e: Event) => (this._importText = (e.target as HTMLTextAreaElement).value)}
          ></textarea>
          <button
            class="primary"
            ?disabled=${this._busy || !this._importText.trim()}
            @click=${this._import}
          >
            <ha-icon icon="mdi:web-plus"></ha-icon>
            ${this._busy ? t("importing") : t("import")}
          </button>
          <button @click=${() => (this._draft = emptyDraft(data.settings.household_size))}>
            <ha-icon icon="mdi:plus"></ha-icon>${t("new_recipe")}
          </button>
        </div>
      </div>
      <input
        class="full search"
        placeholder=${t("search")}
        .value=${this._query}
        @input=${(e: Event) => (this._query = (e.target as HTMLInputElement).value)}
      />
      ${data.recipes.length === 0 ? html`<p class="muted">${t("no_recipes")}</p>` : nothing}
      <div class="recipes">
        ${recipes.map(
          (r) => html`<button class="recipe card" @click=${() => this._openRecipe(r.id)}>
            ${r.image_url
              ? html`<img src=${r.image_url} alt="" loading="lazy" referrerpolicy="no-referrer" />`
              : html`<div class="placeholder"><ha-icon icon="mdi:silverware-fork-knife"></ha-icon></div>`}
            <div class="recipe-name">${r.name}</div>
            <div class="row small muted">
              ${r.total_minutes ? t("minutes", { n: r.total_minutes }) : nothing}
              ${r.tags.slice(0, 3).map((tag) => html`<span class="chip">${tag}</span>`)}
            </div>
          </button>`,
        )}
      </div>
    `;
  }

  private _renderRecipe(recipe: Recipe) {
    const t = localize(this.hass);
    const servings = this._servings ?? recipe.servings_shown;
    return html`<div class="card detail">
      <div class="row">
        <button class="flat" @click=${() => {
          this._recipe = undefined;
          this._servings = undefined;
        }}>
          <ha-icon icon="mdi:arrow-left"></ha-icon>${t("back")}
        </button>
        <span class="grow"></span>
        <button class="primary" @click=${() => this._startCooking({ recipe_id: recipe.id, servings })}>
          <ha-icon icon="mdi:chef-hat"></ha-icon>${t("start_cooking")}
        </button>
        <button @click=${() => this._delete(recipe)}>
          <ha-icon icon="mdi:delete-outline"></ha-icon>${t("delete")}
        </button>
      </div>
      <h2>${recipe.name}</h2>
      ${recipe.description ? html`<p>${recipe.description}</p>` : nothing}
      <div class="row muted">
        ${recipe.total_minutes ? html`<span>${t("minutes", { n: recipe.total_minutes })}</span>` : nothing}
        ${recipe.tags.map((tag) => html`<span class="chip">${tag}</span>`)}
        ${recipe.source.url
          ? html`<a href=${recipe.source.url} target="_blank" rel="noreferrer">${t("source")}: ${recipe.source.name ?? recipe.source.url}</a>`
          : nothing}
      </div>
      <div class="columns">
        <section>
          <h3>${t("ingredients")}</h3>
          <div class="row">
            <button class="flat" ?disabled=${servings <= 1} @click=${() => this._scale(recipe, servings - 1)}>
              <ha-icon icon="mdi:minus"></ha-icon>
            </button>
            <b>${servings} ${t("servings")}</b>
            <button class="flat" @click=${() => this._scale(recipe, servings + 1)}>
              <ha-icon icon="mdi:plus"></ha-icon>
            </button>
          </div>
          <ul>${recipe.ingredients_text.map((line) => html`<li>${line}</li>`)}</ul>
        </section>
        <section>
          <h3>${t("steps")}</h3>
          <ol>
            ${recipe.steps.map(
              (step) => html`<li>
                ${step.text}
                ${step.duration_s ? html`<span class="chip">⏱ ${formatSeconds(step.duration_s)}</span>` : nothing}
                ${step.temperature_c ? html`<span class="chip">🌡 ${step.temperature_c} °C</span>` : nothing}
              </li>`,
            )}
          </ol>
        </section>
      </div>
      ${recipe.notes ? html`<p class="muted">${recipe.notes}</p>` : nothing}
    </div>`;
  }

  private _renderDraft(draft: Draft) {
    const t = localize(this.hass);
    const field = (key: keyof Draft) => (e: Event) => {
      this._draft = {
        ...draft,
        [key]: (e.target as HTMLInputElement | HTMLTextAreaElement).value,
      };
    };
    return html`<div class="card form">
      <h2>${t("new_recipe")}</h2>
      <label>${t("name")}<input .value=${draft.name} @input=${field("name")} /></label>
      <div class="row">
        <label>${t("servings")}<input type="number" min="1" .value=${String(draft.servings)} @input=${field("servings")} /></label>
        <label>${t("total_minutes")}<input type="number" min="0" .value=${draft.total_minutes} @input=${field("total_minutes")} /></label>
      </div>
      <label>${t("ingredients")}<textarea placeholder=${t("ingredients_hint")} .value=${draft.ingredients} @input=${field("ingredients")}></textarea></label>
      <label>${t("steps")}<textarea placeholder=${t("steps_hint")} .value=${draft.steps} @input=${field("steps")}></textarea></label>
      <label>${t("tags")}<input .value=${draft.tags} @input=${field("tags")} /></label>
      <div class="row end">
        <button @click=${() => (this._draft = undefined)}>${t("cancel")}</button>
        <button class="primary" ?disabled=${this._busy || !draft.name.trim()} @click=${() => this._saveDraft(draft)}>
          ${t("save")}
        </button>
      </div>
    </div>`;
  }

  private async _openRecipe(id: string, servings?: number) {
    try {
      this._recipe = await getRecipe(this.hass, id, servings);
      this._servings = this._recipe.servings_shown;
    } catch (err) {
      this._recipe = undefined;
      this._error = errorText(err);
    }
  }

  private _scale(recipe: Recipe, servings: number) {
    if (servings < 1) return;
    this._openRecipe(recipe.id, servings);
  }

  private _import = () => {
    const text = this._importText.trim();
    const isUrl = /^https?:\/\/\S+$/i.test(text);
    this._run(async () => {
      const result = await call<{ recipe: Recipe }>(
        this.hass,
        "import_recipe",
        isUrl ? { url: text } : { text },
      );
      this._importText = "";
      await this._openRecipe(result.recipe.id);
    });
  };

  private _saveDraft(draft: Draft) {
    const lines = (value: string) =>
      value.split("\n").map((l) => l.trim()).filter(Boolean);
    this._run(async () => {
      const result = await call<{ recipe: Recipe }>(this.hass, "create_recipe", {
        name: draft.name.trim(),
        servings: Number(draft.servings) || 1,
        ingredients: lines(draft.ingredients),
        steps: lines(draft.steps),
        tags: draft.tags.split(",").map((s) => s.trim()).filter(Boolean),
        ...(draft.total_minutes ? { total_minutes: Number(draft.total_minutes) } : {}),
      });
      this._draft = undefined;
      await this._openRecipe(result.recipe.id);
    });
  }

  private _delete(recipe: Recipe) {
    const t = localize(this.hass);
    if (!window.confirm(t("delete_confirm", { name: recipe.name }))) return;
    this._run(async () => {
      await call(this.hass, "delete_recipe", { recipe_id: recipe.id }, false);
      this._recipe = undefined;
    });
  }

  // ----- cooking ---------------------------------------------------------

  private _startCooking(data: Record<string, unknown>) {
    this._run(async () => {
      await call(this.hass, "start_cooking", data);
      this._tab = "cooking";
    });
  }

  private _renderCooking(data: Overview) {
    const t = localize(this.hass);
    const state = data.cooking;
    const timers = this._renderTimers();
    if (!state.active || !state.steps || !state.step) {
      const today = isoDate(new Date());
      const meals = data.meals.filter((m) => m.day === today && m.recipe_id);
      return html`<div class="card">
          <p class="muted">${t("not_cooking")}</p>
          ${meals.length
            ? html`<h3>${t("todays_meals")}</h3>
                ${meals.map(
                  (m) => html`<div class="row">
                    <span class="grow">${t(m.slot)}: ${m.title}</span>
                    <button class="primary" @click=${() => this._startCooking({ date: m.day, slot: m.slot })}>
                      <ha-icon icon="mdi:chef-hat"></ha-icon>${t("cook")}
                    </button>
                  </div>`,
                )}`
            : nothing}
        </div>
        ${timers}`;
    }
    const step = state.steps[state.step - 1];
    const go = (extra: Record<string, unknown>) =>
      this._run(() => call(this.hass, "cooking_step", extra));
    return html`<div class="cooking">
      <div class="card step-card">
        <div class="row muted">
          <b class="grow">${state.recipe}</b>
          <span>${t("step_of", { n: state.step, total: state.total_steps ?? 0 })}</span>
        </div>
        <div class="progress"><div style="width:${(100 * state.step) / (state.total_steps || 1)}%"></div></div>
        ${step.group ? html`<div class="muted">${step.group}</div>` : nothing}
        <p class="step-text">${step.text}</p>
        <div class="row">
          ${step.temperature_c ? html`<span class="chip big">🌡 ${step.temperature_c} °C</span>` : nothing}
          ${step.duration_s
            ? html`<button ?disabled=${this._busy} @click=${() => this._run(() => call(this.hass, "start_cooking_timer", {}))}>
                <ha-icon icon="mdi:timer-play-outline"></ha-icon>
                ${t("start_timer", { time: formatSeconds(step.duration_s) })}
              </button>`
            : nothing}
        </div>
        <div class="row nav">
          <button class="big" ?disabled=${state.step <= 1} @click=${() => go({ action: "previous" })}>
            <ha-icon icon="mdi:chevron-left"></ha-icon>${t("previous")}
          </button>
          <span class="grow"></span>
          ${state.step < (state.total_steps ?? 0)
            ? html`<button class="primary big" @click=${() => go({ action: "next" })}>
                ${t("next")}<ha-icon icon="mdi:chevron-right"></ha-icon>
              </button>`
            : html`<button class="primary big" @click=${() =>
                this._run(() => call(this.hass, "finish_cooking", { cooked: true }, false))}>
                <ha-icon icon="mdi:check"></ha-icon>${t("finish")}
              </button>`}
        </div>
      </div>
      <div class="side">
        ${timers}
        <div class="card">
          <h3>${t("ingredients")} (${state.servings} ${t("servings")})</h3>
          <ul>${(state.ingredients ?? []).map((line) => html`<li>${line}</li>`)}</ul>
        </div>
        <div class="card">
          <ol class="steps">
            ${state.steps.map(
              (s, i) => html`<li class=${i + 1 === state.step ? "current" : ""} @click=${() => go({ step: i + 1 })}>
                ${s.text}
              </li>`,
            )}
          </ol>
          <button class="flat" @click=${() =>
            this._run(() => call(this.hass, "finish_cooking", { cooked: false }, false))}>
            <ha-icon icon="mdi:close"></ha-icon>${t("stop")}
          </button>
        </div>
      </div>
    </div>`;
  }

  private _renderTimers() {
    const t = localize(this.hass);
    const running = this._timers.filter((x) => x.status === "active" || x.status === "paused");
    if (!running.length || !this._timerEntity) return nothing;
    const entity = this._timerEntity;
    const timerCall = (service: string, timer: Timer) =>
      this._run(() =>
        this.hass.callService("timer_list", service, { timer_id: timer.timer_id }, { entity_id: entity }),
      );
    return html`<div class="card timers">
      <h3>${t("timers")}</h3>
      ${running.map((timer) => {
        const left = remainingSeconds(timer, this._now);
        return html`<div class="row timer ${left <= 0 ? "done" : ""}">
          <span class="grow">${timer.name ?? ""}</span>
          <b class="time">${formatSeconds(left)}</b>
          <button class="flat" @click=${() => timerCall(timer.status === "paused" ? "unpause_timer" : "pause_timer", timer)}>
            <ha-icon icon=${timer.status === "paused" ? "mdi:play" : "mdi:pause"}></ha-icon>
          </button>
          <button class="flat" @click=${() => timerCall("cancel_timer", timer)}>
            <ha-icon icon="mdi:close"></ha-icon>
          </button>
        </div>`;
      })}
    </div>`;
  }

  static styles = [
    shared,
    css`
      :host {
        display: block;
        min-height: 100vh;
        background: var(--primary-background-color);
      }
      .toolbar {
        display: flex;
        align-items: center;
        gap: 8px;
        height: var(--header-height, 56px);
        padding: 0 12px;
        background: var(--app-header-background-color, var(--primary-color));
        color: var(--app-header-text-color, #fff);
        position: sticky;
        top: 0;
        z-index: 2;
      }
      .title {
        font-size: 20px;
        margin-right: 16px;
      }
      nav {
        display: flex;
        gap: 4px;
        overflow-x: auto;
      }
      .tab {
        background: none;
        border: none;
        color: inherit;
        opacity: 0.75;
        border-radius: 0;
        border-bottom: 2px solid transparent;
        padding: 14px 10px 12px;
      }
      .tab.active {
        opacity: 1;
        border-bottom-color: currentColor;
      }
      main {
        padding: 16px;
        max-width: 1400px;
        margin: 0 auto;
        display: flex;
        flex-direction: column;
        gap: 12px;
      }
      .banner {
        padding: 10px 14px;
        border-radius: 8px;
        background: var(--secondary-background-color);
      }
      .full {
        width: 100%;
      }
      .small {
        font-size: 0.85em;
      }
      .end {
        justify-content: flex-end;
      }
      .week {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
        gap: 10px;
      }
      .day {
        display: flex;
        flex-direction: column;
        gap: 8px;
        padding: 12px;
      }
      .day.today {
        border-color: var(--primary-color);
        border-width: 2px;
      }
      .day-title {
        font-weight: 500;
      }
      .slot {
        border-radius: 8px;
        padding: 8px;
        background: var(--secondary-background-color);
        text-align: left;
        width: 100%;
        box-sizing: border-box;
      }
      .slot.empty {
        border: 1px dashed var(--divider-color);
        background: none;
        justify-content: space-between;
      }
      .slot.cooked {
        opacity: 0.7;
      }
      .meal-title a {
        color: inherit;
        text-decoration: none;
        font-weight: 500;
      }
      .expiring {
        display: flex;
        gap: 6px;
        align-items: center;
        flex-wrap: wrap;
        border-color: var(--warning-color);
      }
      .backdrop {
        position: fixed;
        inset: 0;
        background: rgba(0, 0, 0, 0.4);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 10;
      }
      .dialog {
        width: min(520px, 92vw);
        max-height: 85vh;
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .picker-list {
        overflow-y: auto;
        max-height: 40vh;
        display: flex;
        flex-direction: column;
      }
      .item {
        width: 100%;
        text-align: left;
        border-radius: 6px;
      }
      .item:hover {
        background: var(--secondary-background-color);
      }
      .import-text {
        min-height: 40px;
      }
      .recipes {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
        gap: 12px;
      }
      .recipe {
        display: flex;
        flex-direction: column;
        align-items: stretch;
        text-align: left;
        padding: 0;
        overflow: hidden;
        gap: 6px;
      }
      .recipe img,
      .placeholder {
        width: 100%;
        aspect-ratio: 16 / 10;
        object-fit: cover;
        background: var(--secondary-background-color);
        display: flex;
        align-items: center;
        justify-content: center;
      }
      .recipe-name {
        font-weight: 500;
        padding: 0 12px;
      }
      .recipe .row {
        padding: 0 12px 12px;
      }
      .columns {
        display: grid;
        grid-template-columns: minmax(220px, 1fr) 2fr;
        gap: 24px;
      }
      .columns li {
        margin-bottom: 6px;
      }
      .form {
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .form label {
        display: flex;
        flex-direction: column;
        gap: 4px;
      }
      .cooking {
        display: grid;
        grid-template-columns: 2fr 1fr;
        gap: 12px;
        align-items: start;
      }
      .side {
        display: flex;
        flex-direction: column;
        gap: 12px;
      }
      .step-card {
        display: flex;
        flex-direction: column;
        gap: 14px;
      }
      .step-text {
        font-size: clamp(20px, 3vw, 32px);
        line-height: 1.35;
        margin: 8px 0;
      }
      .progress {
        height: 6px;
        border-radius: 3px;
        background: var(--secondary-background-color);
        overflow: hidden;
      }
      .progress div {
        height: 100%;
        background: var(--primary-color);
      }
      button.big {
        padding: 12px 22px;
        font-size: 1.1em;
      }
      .chip.big {
        font-size: 1em;
        padding: 4px 12px;
      }
      .steps li {
        cursor: pointer;
        margin-bottom: 6px;
        color: var(--secondary-text-color);
      }
      .steps li.current {
        color: var(--primary-text-color);
        font-weight: 500;
      }
      .timer .time {
        font-variant-numeric: tabular-nums;
        font-size: 1.3em;
      }
      .timer.done .time {
        color: var(--error-color);
      }
      @media (max-width: 800px) {
        .cooking,
        .columns {
          grid-template-columns: 1fr;
        }
        .tab span {
          display: none;
        }
      }
    `,
  ];
}
