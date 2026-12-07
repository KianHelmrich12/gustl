import { GustlCookingCard, GustlMealPlanCard } from "./cards";
import { GustlPanel } from "./panel";

const define = (name: string, element: CustomElementConstructor) => {
  if (!customElements.get(name)) customElements.define(name, element);
};

define("gustl-panel", GustlPanel);
define("gustl-meal-plan-card", GustlMealPlanCard);
define("gustl-cooking-card", GustlCookingCard);

interface CustomCard {
  type: string;
  name: string;
  description: string;
  preview?: boolean;
}

const w = window as unknown as { customCards?: CustomCard[] };
w.customCards = w.customCards ?? [];
for (const card of [
  { type: "gustl-meal-plan-card", name: "Gustl – Essensplan", description: "Die nächsten Tage aus dem Gustl-Essensplan." },
  { type: "gustl-cooking-card", name: "Gustl – Kochmodus", description: "Aktueller Kochschritt mit Timern und Steuerung." },
]) {
  if (!w.customCards.some((c) => c.type === card.type)) w.customCards.push({ ...card, preview: true });
}
