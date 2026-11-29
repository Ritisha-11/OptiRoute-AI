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

export function formatMilliseconds(value: number | null | undefined): string {
  return format(value, { maximumFractionDigits: 1 }, " ms");
}

/** Significant digits, because fixed decimals would show a tiny energy value as zero. */
export function formatEnergy(value: number | null | undefined): string {
  return format(value, { maximumSignificantDigits: 3 }, " Wh");
}
