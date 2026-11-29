import type { Source } from "./api/types";

/** Explains a step that did not run, using only the request options and the response. */
export function skipReason(enabled: boolean, source: Source): string {
  if (!enabled) return "Turned off in Settings.";
  if (source === "cache") return "Not needed: a saved answer was reused.";
  return "The backend did not run this step.";
}
