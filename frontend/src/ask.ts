import { LitElement, css, html, nothing, type PropertyValues } from "lit";
import { call, errorText, isoDate, today } from "./api";
import { formatMinutes, localize, type Key } from "./i18n";
import { shared } from "./styles";
import type { HomeAssistant, MealIdea, Overview, RecipeSuggestion, Suggestions } from "./types";
import { startVoice, voiceRoute } from "./voice";

interface ChatMessage {
  from: "user" | "assistant";
  text: string;
  /** The question could not be answered; ``text`` is the error. */
  error?: boolean;
}

/** Example questions shown as one-tap chips while the chat is empty. */
const PROMPTS: Key[] = ["prompt_today", "prompt_tomorrow", "prompt_quick"];

interface AssistPipeline {
  id: string;
  name: string;
  conversation_engine: string;
  conversation_language: string;
}

interface ConversationResult {
  conversation_id: string | null;
  response: { speech?: { plain?: { speech?: string } } };
}

/** "What can I cook?": a chat with Assist and suggestions from the pantry. */
export class GustlAsk extends LitElement {
  static properties = {
    hass: { attribute: false },
    data: { attribute: false },
    chat: { type: Boolean },
    embedded: { type: Boolean, reflect: true },
    _chat: { state: true },
    _pipelines: { state: true },
    _pipeline: { state: true },
    _pipelinesReady: { state: true },
    _question: { state: true },
    _asking: { state: true },
    _have: { state: true },
    _wishes: { state: true },
    _result: { state: true },
    _loading: { state: true },
    _open: { state: true },
    _note: { state: true },
    _error: { state: true },
  };

  declare hass: HomeAssistant;
  declare data: Overview;
  /** Show the chat with Assist. */
  declare chat: boolean;
  /** Inside a dashboard card: no boxes, no "show recipe". */
  declare embedded: boolean;
  declare _chat: ChatMessage[];
  /** Assist pipelines; the chat uses the agent of the chosen one. */
  declare _pipelines: AssistPipeline[];
  declare _pipeline?: string;
  /** The pipelines were asked for (or Assist is not set up). */
  declare _pipelinesReady: boolean;
  declare _question: string;
  declare _asking: boolean;
  declare _have: string;
  declare _wishes: string;
  declare _result?: Suggestions;
  declare _loading: boolean;
  declare _open?: string;
  declare _note?: string;
  declare _error?: string;

  private _conversationId: string | null = null;
  private _pipelinesLoaded = false;

  protected willUpdate(): void {
    if (this.chat && this.hass && !this._pipelinesLoaded) {
      this._pipelinesLoaded = true;
      this._loadPipelines();
    }
  }

  /** Use the agent of the preferred Assist pipeline, not the built-in one. */
  private async _loadPipelines(): Promise<void> {
    try {
      const result = await this.hass.callWS<{
        pipelines: AssistPipeline[];
        preferred_pipeline: string | null;
      }>({ type: "assist_pipeline/pipeline/list" });
      this._pipelines = result.pipelines;
      this._pipeline = result.preferred_pipeline ?? result.pipelines[0]?.id;
    } catch {
      // Assist is not set up: the built-in agent answers.
    } finally {
      this._pipelinesReady = true;
    }
  }

  private get _selected(): AssistPipeline | undefined {
    return this._pipelines.find((p) => p.id === this._pipeline);
  }

  /** The built-in agent only knows fixed sentences, not questions about recipes. */
  private get _builtinAgent(): boolean {
    // Unknown until the pipelines are loaded: no hint flashes up meanwhile.
    if (!this._pipelinesReady) return false;
    const agent = this._selected?.conversation_engine ?? "conversation.home_assistant";
    return agent === "conversation.home_assistant" || agent === "homeassistant";
  }
  /** The food at hand the shown suggestions were made for (empty: pantry). */
  private _asked: string[] = [];

  constructor() {
    super();
    this.chat = true;
    this.embedded = false;
    this._chat = [];
    this._pipelines = [];
    this._pipelinesReady = false;
    this._question = "";
    this._asking = false;
    this._have = "";
    this._wishes = "";
    this._loading = false;
  }

  protected render() {
    const t = localize(this.hass);
    return html`
      ${this._error ? html`<div class="banner error">${this._error}</div>` : nothing}
      ${this._note ? html`<div class="banner">${this._note}</div>` : nothing}
      ${this.chat ? this._renderChat() : nothing}

      <section class="card">
        <h3>${t("suggestions")}</h3>
        <div class="row wrap">
          <input
            class="grow"
            .value=${this._have}
            placeholder=${t("at_hand")}
            aria-label=${t("at_hand")}
            @input=${(e: Event) => (this._have = (e.target as HTMLInputElement).value)}
          />
          <input
            class="grow"
            .value=${this._wishes}
            placeholder=${t("wishes")}
            aria-label=${t("wishes")}
            @input=${(e: Event) => (this._wishes = (e.target as HTMLInputElement).value)}
          />
          <button
            class="primary"
            ?disabled=${this._loading}
            aria-busy=${this._loading ? "true" : "false"}
            @click=${this._suggest}
          >
            <ha-icon icon="mdi:lightbulb-on-outline"></ha-icon>
            ${this._loading ? t("thinking") : t("suggest")}
          </button>
        </div>
        ${this._result ? this._renderResult(this._result) : nothing}
      </section>
    `;
  }

  private _renderChat() {
    const t = localize(this.hass);
    const voice = voiceRoute(this.hass);
    const empty = !this._chat.length && !this._asking;
    return html`<section class="card chat">
        <div class="messages" role="log" aria-live="polite" aria-label=${t("ask")}>
          ${empty && !this._builtinAgent
            ? html`<div class="empty">
                <ha-icon icon="mdi:chat-processing-outline"></ha-icon>
                <span>${t("chat_empty")}</span>
              </div>`
            : nothing}
          ${this._chat.map(
            (m) => html`<div class="message ${m.from} ${m.error ? "failed" : ""}">${m.text}</div>`,
          )}
          ${this._asking
            ? html`<div class="message assistant typing" aria-label=${t("thinking")}>
                <span></span><span></span><span></span>
              </div>`
            : nothing}
        </div>
        ${this._builtinAgent ? html`<p class="hint">${t("builtin_agent_hint")}</p>` : nothing}
        ${this._chat.length || this._builtinAgent
          ? nothing
          : html`<div class="prompts">
              ${PROMPTS.map(
                (key) => html`<button
                  type="button"
                  class="prompt"
                  ?disabled=${this._asking}
                  @click=${() => this._send(t(key))}
                >
                  ${t(key)}
                </button>`,
              )}
            </div>`}
        <form class="row nowrap" @submit=${this._ask}>
          <input
            class="grow"
            .value=${this._question}
            placeholder=${t("ask_placeholder")}
            aria-label=${t("ask_placeholder")}
            enterkeyhint="send"
            autocomplete="off"
            @input=${(e: Event) => (this._question = (e.target as HTMLInputElement).value)}
          />
          ${voice
            ? html`<button
                type="button"
                class="icon"
                title=${t("voice")}
                aria-label=${t("voice")}
                @click=${this._voice}
              >
                <ha-icon icon="mdi:microphone"></ha-icon>
              </button>`
            : nothing}
          <button
            class="primary"
            type="submit"
            title=${t("send")}
            aria-label=${t("send")}
            ?disabled=${this._asking || !this._question.trim()}
          >
            <ha-icon icon="mdi:send"></ha-icon><span class="label">${t("send")}</span>
          </button>
        </form>
        ${this._pipelines.length > 1 || this._chat.length
          ? html`<div class="row">
              ${this._pipelines.length > 1
                ? html`<select
                    class="agent"
                    aria-label=${t("assistant")}
                    title=${t("assistant")}
                    .value=${this._pipeline ?? ""}
                    @change=${(e: Event) => {
                      this._pipeline = (e.target as HTMLSelectElement).value;
                      this._reset();
                    }}
                  >
                    ${this._pipelines.map(
                      (p) => html`<option value=${p.id} ?selected=${p.id === this._pipeline}>${p.name}</option>`,
                    )}
                  </select>`
                : nothing}
              <span class="grow"></span>
              ${this._chat.length
                ? html`<button type="button" class="flat" @click=${this._reset}>
                    <ha-icon icon="mdi:refresh"></ha-icon>${t("new_chat")}
                  </button>`
                : nothing}
            </div>`
          : nothing}
        <details class="muted small">
          <summary>${t("chat_how")}</summary>
          ${voice ? html`<p>${t("voice_hint")}</p>` : nothing}
          <p>${t("chat_hint")}</p>
        </details>
      </section>`;
  }

  private _renderResult(result: Suggestions) {
    const t = localize(this.hass);
    return html`
      ${result.available.length
        ? html`<div class="muted small">${t("at_hand_used")}: ${result.available.join(", ")}</div>`
        : nothing}
      <h4>${t("from_recipes")}</h4>
      ${result.recipes.length
        ? html`<div class="grid">${result.recipes.map((r) => this._renderRecipe(r))}</div>`
        : html`<p class="muted">${t("no_suggestions")}</p>`}
      <h4>${t("ideas")}</h4>
      ${result.ideas.length
        ? html`<div class="grid">${result.ideas.map((i) => this._renderIdea(i))}</div>`
        : html`<p class="muted">${t("no_ai_ideas")}</p>`}
    `;
  }

  private _missing(missing: string[]) {
    const t = localize(this.hass);
    return missing.length
      ? html`<div class="small"><b>${t("missing")}:</b> ${missing.join(", ")}</div>`
      : html`<div class="small ok">✓ ${t("nothing_missing")}</div>`;
  }

  private _renderRecipe(r: RecipeSuggestion) {
    const t = localize(this.hass);
    const slot = this.data.settings.slots[this.data.settings.slots.length - 1] ?? "dinner";
    return html`<div class="suggestion">
      <div class="name">${r.recipe}</div>
      <div class="small muted">
        ${r.total_minutes ? formatMinutes(this.hass, r.total_minutes) + " · " : ""}${t("uses")}:
        ${r.uses.join(", ")}
      </div>
      ${this._missing(r.missing)}
      <div class="row wrap">
        ${this.embedded
          ? nothing
          : html`<button @click=${() => this._event("gustl-open-recipe", r.recipe_id)}>
              <ha-icon icon="mdi:book-open-variant"></ha-icon>${t("show_recipe")}
            </button>`}
        <button
          @click=${() =>
            this._do(async () => {
              await call(this.hass, "set_meal", { date: isoDate(today(this.hass)), slot, recipe_id: r.recipe_id });
              return t("planned", { n: 1 });
            })}
        >
          <ha-icon icon="mdi:calendar-plus"></ha-icon>${t("plan_today")}
        </button>
        ${r.missing.length
          ? html`<button
              @click=${() =>
                this._do(async () => {
                  const res = await call<{ added: string[] }>(this.hass, "add_to_shopping_list", {
                    recipe_id: r.recipe_id,
                    ...(this._asked.length ? { ingredients: this._asked } : {}),
                  });
                  return t("added", { n: res.added.length });
                })}
            >
              <ha-icon icon="mdi:cart-plus"></ha-icon>${t("add_missing")}
            </button>`
          : nothing}
      </div>
    </div>`;
  }

  private _renderIdea(idea: MealIdea) {
    const t = localize(this.hass);
    const open = this._open === idea.name;
    return html`<div class="suggestion idea">
      <div class="name">${idea.name}</div>
      ${idea.description ? html`<div class="small">${idea.description}</div>` : nothing}
      <div class="small muted">
        ${idea.total_minutes ? formatMinutes(this.hass, idea.total_minutes) : ""}
        ${idea.uses.length ? html` · ${t("uses")}: ${idea.uses.join(", ")}` : nothing}
      </div>
      ${this._missing(idea.missing)}
      <button class="flat small" @click=${() => (this._open = open ? undefined : idea.name)}>
        <ha-icon icon=${open ? "mdi:chevron-up" : "mdi:chevron-down"}></ha-icon>
        ${t("ingredients")} & ${t("steps")}
      </button>
      ${open
        ? html`<ul class="small">${idea.ingredients.map((i) => html`<li>${i}</li>`)}</ul>
            <ol class="small">${idea.steps.map((s) => html`<li>${s}</li>`)}</ol>`
        : nothing}
      <div class="row wrap">
        <button
          @click=${() =>
            this._do(async () => {
              const res = await call<{ recipe: { id: string } }>(this.hass, "create_recipe", {
                name: idea.name,
                servings: idea.servings,
                ingredients: idea.ingredients,
                steps: idea.steps,
                tags: idea.tags,
                ...(idea.description ? { description: idea.description } : {}),
                ...(idea.total_minutes ? { total_minutes: idea.total_minutes } : {}),
              });
              if (!this.embedded) this._event("gustl-open-recipe", res.recipe.id);
              return t("saved");
            })}
        >
          <ha-icon icon="mdi:content-save-outline"></ha-icon>${t("save_recipe")}
        </button>
        ${idea.missing.length
          ? html`<button
              @click=${() =>
                this._do(async () => {
                  const res = await call<{ added: string[] }>(this.hass, "add_to_shopping_list", {
                    items: idea.missing,
                  });
                  return t("added", { n: res.added.length });
                })}
            >
              <ha-icon icon="mdi:cart-plus"></ha-icon>${t("add_missing")}
            </button>`
          : nothing}
      </div>
    </div>`;
  }

  private _event(name: string, detail: unknown) {
    this.dispatchEvent(new CustomEvent(name, { detail, bubbles: true, composed: true }));
  }

  private async _do(action: () => Promise<string>) {
    this._error = undefined;
    this._note = undefined;
    try {
      this._note = await action();
    } catch (err) {
      this._error = errorText(err);
    }
  }

  private _suggest = async () => {
    this._loading = true;
    this._error = undefined;
    this._note = undefined;
    const have = this._have
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);
    try {
      this._asked = have;
      this._result = await call<Suggestions>(this.hass, "suggest_meals", {
        ...(have.length ? { ingredients: have } : {}),
        ...(this._wishes.trim() ? { wishes: this._wishes.trim() } : {}),
      });
    } catch (err) {
      this._error = errorText(err);
    } finally {
      this._loading = false;
    }
  };

  private _ask = (e: Event) => {
    e.preventDefault();
    this._send(this._question);
  };

  private _voice = () => {
    startVoice(this, this.hass, this._pipeline);
  };

  private async _send(question: string): Promise<void> {
    const text = question.trim();
    if (!text || this._asking) return;
    this._chat = [...this._chat, { from: "user", text }];
    this._question = "";
    this._asking = true;
    this._error = undefined;
    try {
      const result = await this.hass.callWS<ConversationResult>({
        type: "conversation/process",
        text,
        conversation_id: this._conversationId,
        ...(this._selected
          ? {
              agent_id: this._selected.conversation_engine,
              language: this._selected.conversation_language,
            }
          : { language: this.hass.language }),
      });
      this._conversationId = result.conversation_id;
      const answer = result.response?.speech?.plain?.speech ?? "";
      this._chat = [...this._chat, { from: "assistant", text: answer || "…" }];
    } catch (err) {
      // Keep the question so it can be sent again with one tap.
      this._chat = [...this._chat, { from: "assistant", text: errorText(err), error: true }];
      if (!this._question) this._question = text;
    } finally {
      this._asking = false;
    }
  }

  protected updated(changed: PropertyValues): void {
    if (changed.has("_chat") || changed.has("_asking")) {
      const messages = this.renderRoot.querySelector<HTMLElement>(".messages");
      if (messages) messages.scrollTop = messages.scrollHeight;
    }
  }

  private _reset = () => {
    this._chat = [];
    this._conversationId = null;
  };

  static styles = [
    shared,
    css`
      :host {
        display: flex;
        flex-direction: column;
        gap: 12px;
      }
      .banner {
        padding: 10px 14px;
        border-radius: 8px;
        background: var(--secondary-background-color);
      }
      .nowrap {
        flex-wrap: nowrap;
      }
      select.agent {
        max-width: 60%;
        padding: 8px;
        border-radius: 8px;
        border: 1px solid var(--divider-color);
        background: var(--card-background-color);
        color: var(--primary-text-color);
      }
      .nowrap input {
        min-width: 0;
      }
      :host([embedded]) .card {
        border: none;
        padding: 0;
        background: none;
      }
      .chat {
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .messages {
        display: flex;
        flex-direction: column;
        gap: 8px;
        max-height: 50vh;
        overflow-y: auto;
      }
      .message {
        padding: 8px 12px;
        border-radius: 12px;
        max-width: 80%;
        white-space: pre-wrap;
      }
      .message.user {
        align-self: flex-end;
        background: var(--primary-color);
        color: var(--text-primary-color, #fff);
      }
      .message.assistant {
        align-self: flex-start;
        background: var(--secondary-background-color);
      }
      .message.failed {
        color: var(--error-color);
      }
      .empty {
        display: flex;
        align-items: center;
        gap: 10px;
        color: var(--secondary-text-color);
        padding: 4px 2px;
      }
      .empty ha-icon {
        --mdc-icon-size: 28px;
        flex: none;
      }
      .typing {
        display: flex;
        gap: 4px;
        padding: 12px 14px;
      }
      .typing span {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: var(--secondary-text-color);
        animation: blink 1.2s infinite ease-in-out;
      }
      .typing span:nth-child(2) {
        animation-delay: 0.2s;
      }
      .typing span:nth-child(3) {
        animation-delay: 0.4s;
      }
      @keyframes blink {
        0%,
        80%,
        100% {
          opacity: 0.25;
        }
        40% {
          opacity: 1;
        }
      }
      @media (prefers-reduced-motion: reduce) {
        .typing span {
          animation: none;
          opacity: 0.6;
        }
      }
      .hint {
        margin: 0;
        padding: 10px 14px;
        border-radius: 8px;
        border: 1px solid var(--warning-color, #ffa600);
      }
      .prompts {
        display: flex;
        gap: 8px;
        overflow-x: auto;
        scrollbar-width: none;
        padding-bottom: 2px;
      }
      .prompt {
        white-space: nowrap;
        flex: none;
        border-color: var(--primary-color);
        color: var(--primary-color);
      }
      details summary {
        cursor: pointer;
        padding: 4px 0;
      }
      details p {
        margin: 6px 0;
      }
      @media (max-width: 600px) {
        .label {
          display: none;
        }
        .prompts {
          flex-wrap: wrap;
        }
        .prompt {
          white-space: normal;
          flex: 1 1 auto;
          text-align: left;
        }
      }
      .wrap {
        flex-wrap: wrap;
      }
      .small {
        font-size: 0.9em;
      }
      .ok {
        color: var(--success-color, green);
      }
      .grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
        gap: 10px;
      }
      .suggestion {
        border: 1px solid var(--divider-color);
        border-radius: 10px;
        padding: 10px 12px;
        display: flex;
        flex-direction: column;
        gap: 6px;
      }
      .idea {
        border-style: dashed;
      }
      .name {
        font-weight: 500;
      }
      h4 {
        margin: 14px 0 6px;
      }
      ul,
      ol {
        margin: 0;
        padding-left: 20px;
      }
    `,
  ];
}
