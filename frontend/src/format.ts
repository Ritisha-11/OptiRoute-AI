export const DASH = "—";

function format(
  value: number | null | undefined,
  options: Intl.NumberFormatOptions,
  unit = "",
): string {
  if (value === null || value === undefined) return DASH;
  return value.toLocaleString("en-US", options) + unit;
}

export function formatCount(value: number | null | undefined): string {
  return format(value, { maximumFractionDigits: 0 });
}

export function formatScore(value: number | null | undefined): string {
  return format(value, { maximumFractionDigits: 3 });
}

/** Uses seconds from one second upwards. */
export function formatDuration(milliseconds: number | null | undefined): string {
  if (milliseconds && milliseconds >= 1000) {
    return format(milliseconds / 1000, { maximumFractionDigits: 1 }, " s");
  }
  return format(milliseconds, { maximumFractionDigits: 0 }, " ms");
}

/** Significant digits, because fixed decimals would show a tiny energy value as zero. */
export function formatEnergy(value: number | null | undefined): string {
  return format(value, { maximumSignificantDigits: 3 }, " Wh");
}
