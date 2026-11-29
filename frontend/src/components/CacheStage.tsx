import type { CacheResult, Source } from "../api/types";
import { DASH, formatScore } from "../format";
import { skipReason } from "../skipReason";
import { Stage } from "./Stage";
import { ValueList } from "./ValueList";

interface CacheStageProps {
  cache: CacheResult | null;
  enabled: boolean;
  source: Source;
}

function describe({ hit, similarity }: CacheResult): string {
  if (hit) return "Reused a saved answer to a matching question.";
  return similarity === null ? "There were no saved answers yet." : "No saved answer matched.";
}

export function CacheStage({ cache, enabled, source }: CacheStageProps) {
  if (!cache) {
    return <Stage title="2. Semantic cache" outcome={skipReason(enabled, source)} />;
  }
  return (
    <Stage title="2. Semantic cache" outcome={describe(cache)}>
      <ValueList
        items={[
          { label: "Similarity to the closest question", value: formatScore(cache.similarity) },
          { label: "Matched question", value: cache.matched_prompt ?? DASH },
          { label: "Match checks by the large model", value: String(cache.checks) },
        ]}
      />
    </Stage>
  );
}
