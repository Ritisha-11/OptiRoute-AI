import { expect, it } from "vitest";

import { DASH, formatCount, formatDuration, formatEnergy, formatScore } from "./format";

it.each([formatCount, formatDuration, formatEnergy, formatScore])(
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

it("shows short times in milliseconds and longer times in seconds", () => {
  expect(formatDuration(903.2)).toBe("903 ms");
  expect(formatDuration(16_416)).toBe("16.4 s");
});
