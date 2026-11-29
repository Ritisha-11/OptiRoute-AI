import type { Source } from "./api/types";

/** Explains a stage that did not run, using only the request options and the response. */
export function skipReason(enabled: boolean, source: Source): string {
  if (!enabled) return "Skipped: turned off for this query.";
  if (source === "cache") return "Skipped: the answer came from the cache.";
  return "Skipped: the backend did not run this stage.";
}
