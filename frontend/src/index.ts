import { GustlCookingCard, GustlMealPlanCard } from "./cards";
import { GustlAsk } from "./ask";
import { GustlPanel } from "./panel";
import { GustlShopping } from "./shopping";

const define = (name: string, element: CustomElementConstructor) => {
  if (!customElements.get(name)) customElements.define(name, element);
};

define("gustl-ask", GustlAsk);
define("gustl-shopping", GustlShopping);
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
const german = (document.documentElement.lang || navigator.language).startsWith("de");
const cards = german
  ? [
      { type: "gustl-meal-plan-card", name: "Gustl – Essensplan", description: "Die nächsten Tage aus dem Gustl-Essensplan." },
      { type: "gustl-cooking-card", name: "Gustl – Kochmodus", description: "Aktueller Kochschritt mit Timern und Steuerung." },
    ]
  : [
      { type: "gustl-meal-plan-card", name: "Gustl – Meal plan", description: "The next days of the Gustl meal plan." },
      { type: "gustl-cooking-card", name: "Gustl – Cooking mode", description: "The current cooking step with timers and controls." },
    ];
for (const card of cards) {
  if (!w.customCards.some((c) => c.type === card.type)) w.customCards.push({ ...card, preview: true });
}
