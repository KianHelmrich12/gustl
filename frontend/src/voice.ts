import type { HomeAssistant } from "./types";

/** How the microphone button reaches Home Assistant's own voice assistant. */
export type VoiceRoute = "app" | "dialog";

const DIALOG = "ha-voice-command-dialog";

/**
 * Where voice input can go, or ``undefined`` if nowhere.
 *
 * - ``app``: the Companion app has a native Assist screen (phones, tablets).
 * - ``dialog``: the Assist dialog of the Home Assistant frontend. Its code is
 *   loaded lazily by the frontend itself, so it is only used once it exists;
 *   a custom panel cannot load it on its own.
 */
export function voiceRoute(hass: HomeAssistant | undefined): VoiceRoute | undefined {
  if (!hass) return undefined;
  if (hass.auth?.external?.config?.hasAssist) return "app";
  const conversation = hass.config?.components?.includes("conversation") ?? true;
  if (conversation && customElements.get(DIALOG)) return "dialog";
  return undefined;
}

/** Open Home Assistant's voice assistant and start listening. */
export function startVoice(
  element: HTMLElement,
  hass: HomeAssistant,
  pipelineId: string | undefined,
): boolean {
  const route = voiceRoute(hass);
  const pipeline_id = pipelineId ?? "last_used";
  if (route === "app") {
    hass.auth!.external!.fireMessage({
      type: "assist/show",
      payload: { pipeline_id, start_listening: true },
    });
    return true;
  }
  if (route === "dialog") {
    element.dispatchEvent(
      new CustomEvent("show-dialog", {
        bubbles: true,
        composed: true,
        detail: {
          dialogTag: DIALOG,
          dialogImport: () => customElements.whenDefined(DIALOG),
          dialogParams: { pipeline_id, start_listening: true },
        },
      }),
    );
    return true;
  }
  return false;
}
