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
  if (hit) return "Hit: a stored answer was reused.";
  return similarity === null ? "Miss: the cache was empty." : "Miss.";
}

export function CacheStage({ cache, enabled, source }: CacheStageProps) {
  if (!cache) {
    return <Stage title="Cache" outcome={skipReason(enabled, source)} />;
  }
  return (
    <Stage title="Cache" outcome={describe(cache)}>
      <ValueList
        items={[
          { label: "Similarity", value: formatScore(cache.similarity) },
          { label: "Matched prompt", value: cache.matched_prompt ?? DASH },
          { label: "Match checks by the large model", value: String(cache.checks) },
        ]}
      />
    </Stage>
  );
}
