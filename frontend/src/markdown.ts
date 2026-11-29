const CODE = /(```[\s\S]*?(?:```|$)|`[^`\n]*`)/;
const INLINE_FORMULA = /(?<![\\$])\$(?!\$)([^$\n]*[\\^_][^$\n]*)\$(?!\$)/g;

/** Marks `$...$` as a formula only if it contains LaTeX, so prices such as $5 stay as text. */
export function markInlineFormulas(text: string): string {
  return text
    .split(CODE)
    .map((part, index) => (index % 2 ? part : part.replace(INLINE_FORMULA, "$$$$$1$$$$")))
    .join("");
}
