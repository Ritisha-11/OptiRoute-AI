import type { Optimization } from "../api/types";
import { formatCount, formatScore } from "../format";
import { PromptPanel } from "./PromptPanel";
import { Stage } from "./Stage";
import { ValueList } from "./ValueList";

interface OptimizationStageProps {
  optimization: Optimization;
  enabled: boolean;
}

function describe(optimization: Optimization, enabled: boolean): string {
  const { applied, reason, original_tokens, optimized_tokens } = optimization;
  if (!enabled) return "Turned off in Settings. Your original prompt was used.";
  if (applied) {
    return `Shortened your prompt from ${formatCount(original_tokens)} to ${formatCount(optimized_tokens)} tokens.`;
  }
  if (reason) return `Kept your original prompt because ${reason}.`;
  return "Kept your original prompt: no shorter version was found.";
}

export function OptimizationStage({ optimization, enabled }: OptimizationStageProps) {
  const { original, optimized, original_tokens, optimized_tokens, similarity, applied } =
    optimization;
  return (
    <Stage title="1. Prompt optimizer" outcome={describe(optimization, enabled)}>
      <div className="grid gap-3 md:grid-cols-2">
        <PromptPanel title="Original prompt" text={original} tokens={original_tokens} />
        {enabled && (
          <PromptPanel
            title={applied ? "Optimized prompt" : "Prompt used (unchanged)"}
            text={optimized}
            tokens={optimized_tokens}
          />
        )}
      </div>
      {enabled && (
        <ValueList items={[{ label: "Similarity to original", value: formatScore(similarity) }]} />
      )}
    </Stage>
  );
}
