import { expect, it } from "vitest";

import { markInlineFormulas } from "./markdown";

it.each([
  ["prices", "It costs $5 and then $10."],
  ["block formulas", "$$\nx^2\n$$"],
  ["code", "Run `echo $A_B$` or:\n```\n$A_B$\n```"],
  ["unfinished code", "```\n$A_B$"],
])("leaves %s unchanged", (_name, text) => {
  expect(markInlineFormulas(text)).toBe(text);
});

it("marks inline LaTeX as a formula", () => {
  expect(markInlineFormulas("Use $ x^2 $ here.")).toBe("Use $$ x^2 $$ here.");
});
