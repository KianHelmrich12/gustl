import { LitElement, css, html, nothing } from "lit";
import { live } from "lit/directives/live.js";
import { repeat } from "lit/directives/repeat.js";
import { errorText } from "./api";
import { localize } from "./i18n";
import { shared } from "./styles";
import type { HomeAssistant, Overview, ShoppingEntry } from "./types";

type Key = Parameters<ReturnType<typeof localize>>[0];

/** The shopping list, grouped by supermarket aisle. */
export class GustlShopping extends LitElement {
  static properties = {
    hass: { attribute: false },
    data: { attribute: false },
    _text: { state: true },
    _error: { state: true },
  };

  declare hass: HomeAssistant;
  declare data: Overview;
  declare _text: string;
  declare _error?: string;

  constructor() {
    super();
    this._text = "";
  }

  private get _entity(): string | undefined {
    return this.data.entities.shopping_list;
  }

  protected render() {
    const t = localize(this.hass);
    const open = this.data.shopping.filter((i) => !i.done);
    const done = this.data.shopping.filter((i) => i.done);
    const groups = this.data.aisles
      .map((aisle) => ({ aisle, items: open.filter((i) => i.aisle === aisle) }))
      .filter((g) => g.items.length);
    const known = new Set(this.data.aisles);
    const rest = open.filter((i) => !known.has(i.aisle));
    if (rest.length) groups.push({ aisle: "other", items: rest });

    return html`
      ${this._error ? html`<div class="banner error">${this._error}</div>` : nothing}
      <section class="card">
        <form class="row nowrap" @submit=${this._add}>
          <input
            class="grow"
            .value=${this._text}
            placeholder=${t("add_item")}
            @input=${(e: Event) => (this._text = (e.target as HTMLInputElement).value)}
          />
          <button class="primary" type="submit" title=${t("add")} ?disabled=${!this._text.trim()}>
            <ha-icon icon="mdi:plus"></ha-icon><span class="label">${t("add")}</span>
          </button>
        </form>
        ${!open.length && !done.length ? html`<p class="muted">${t("shopping_empty")}</p>` : nothing}
        ${groups.map(
          (g) => html`<h4>${t(`aisle_${g.aisle}` as Key)}</h4>
            <ul>
              ${repeat(g.items, (i) => i.uid, (item) => this._renderItem(item))}
            </ul>`,
        )}
        ${done.length
          ? html`<div class="row done-head">
                <h4 class="grow">${t("done_items")} (${done.length})</h4>
                <button class="flat" @click=${this._clearDone}>
                  <ha-icon icon="mdi:broom"></ha-icon>${t("clear_done")}
                </button>
              </div>
              <ul class="done">
                ${repeat(done, (i) => i.uid, (item) => this._renderItem(item))}
              </ul>`
          : nothing}
      </section>
    `;
  }

  private _renderItem(item: ShoppingEntry) {
    return html`<li>
      <label>
        <input type="checkbox" .checked=${live(item.done)} @change=${() => this._toggle(item)} />
        <span class=${item.done ? "struck" : ""}>${item.summary}</span>
      </label>
      ${item.sources.length ? html`<span class="muted small">${item.sources.join(", ")}</span>` : nothing}
    </li>`;
  }

  private async _todo(service: string, data: Record<string, unknown> = {}) {
    if (!this._entity) return;
    this._error = undefined;
    try {
      await this.hass.callService("todo", service, data, { entity_id: this._entity });
    } catch (err) {
      this._error = errorText(err);
    }
  }

  private _toggle(item: ShoppingEntry) {
    return this._todo("update_item", {
      item: item.uid,
      status: item.done ? "needs_action" : "completed",
    });
  }

  private _add = async (e: Event) => {
    e.preventDefault();
    const text = this._text.trim();
    if (!text) return;
    this._text = "";
    await this._todo("add_item", { item: text });
  };

  private _clearDone = () => this._todo("remove_completed_items");

  static styles = [
    shared,
    css`
      .banner {
        padding: 10px 14px;
        border-radius: 8px;
        margin-bottom: 12px;
      }
      h4 {
        margin: 16px 0 4px;
        color: var(--secondary-text-color);
        font-size: 0.85em;
        text-transform: uppercase;
        letter-spacing: 0.04em;
      }
      ul {
        list-style: none;
        margin: 0;
        padding: 0;
      }
      li {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        padding: 6px 0;
        border-bottom: 1px solid var(--divider-color);
      }
      label {
        display: flex;
        align-items: center;
        gap: 10px;
        cursor: pointer;
      }
      input[type="checkbox"] {
        width: 20px;
        height: 20px;
      }
      .struck {
        text-decoration: line-through;
        color: var(--secondary-text-color);
      }
      .small {
        font-size: 0.85em;
      }
      .nowrap {
        flex-wrap: nowrap;
      }
      .nowrap input {
        min-width: 0;
      }
      @media (max-width: 600px) {
        .label {
          display: none;
        }
      }
      .done-head {
        align-items: center;
      }
    `,
  ];
}
