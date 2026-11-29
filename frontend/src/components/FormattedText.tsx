import Markdown, { type Components } from "react-markdown";
import rehypeKatex from "rehype-katex";
import remarkMath, { type Options as MathOptions } from "remark-math";

import { markInlineFormulas } from "../markdown";

const MATH_OPTIONS: MathOptions = { singleDollarTextMath: false };
// The page already uses h1 and h2.
const COMPONENTS: Components = { h1: "h3", h2: "h3" };

interface FormattedTextProps {
  text: string;
}

/** Shows Markdown and formulas. HTML stays as text, and images are not loaded. */
export function FormattedText({ text }: FormattedTextProps) {
  return (
    <div className="answer leading-relaxed wrap-anywhere">
      <Markdown
        remarkPlugins={[[remarkMath, MATH_OPTIONS]]}
        rehypePlugins={[rehypeKatex]}
        components={COMPONENTS}
        disallowedElements={["img"]}
      >
        {markInlineFormulas(text)}
      </Markdown>
    </div>
  );
}
