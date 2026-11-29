import { expect, it } from "vitest";

import { DASH, formatCount, formatEnergy, formatMilliseconds, formatScore } from "./format";

it.each([formatCount, formatEnergy, formatMilliseconds, formatScore])(
  "shows a dash for a missing value but keeps a real zero",
  (formatter) => {
    expect(formatter(null)).toBe(DASH);
    expect(formatter(undefined)).toBe(DASH);
    expect(formatter(0)).toMatch(/^0/);
  },
);

it("does not round a tiny energy value to zero", () => {
  expect(formatEnergy(0.0000123)).toBe("0.0000123 Wh");
});
