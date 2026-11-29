import type { Optimization } from "../api/types";
import { formatScore } from "../format";
import { PromptPanel } from "./PromptPanel";
import { Stage } from "./Stage";
import { ValueList } from "./ValueList";

interface OptimizationStageProps {
  optimization: Optimization;
  enabled: boolean;
}

function describe({ applied, reason }: Optimization, enabled: boolean): string {
  if (!enabled) return "Skipped: turned off for this query. The original prompt was used.";
  if (applied) return "Rewrite applied.";
  if (reason) return `Rewrite rejected: ${reason}`;
  return "No rewrite was applied. The original prompt was used.";
}

export function OptimizationStage({ optimization, enabled }: OptimizationStageProps) {
  const { original, optimized, original_tokens, optimized_tokens, similarity, applied } =
    optimization;
  return (
    <Stage title="Optimization" outcome={describe(optimization, enabled)}>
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
