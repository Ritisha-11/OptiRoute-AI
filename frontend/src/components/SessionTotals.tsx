import type { SessionMetrics } from "../api/types";
import { formatCount, formatDuration, formatEnergy } from "../format";
import type { Resource } from "../hooks/usePolledResource";
import { Card } from "./Card";
import { ClearCacheButton } from "./ClearCacheButton";
import { Disclosure } from "./Disclosure";
import { StatTiles } from "./StatTiles";
import { type LabelledValue, ValueList } from "./ValueList";

function mainItems(data: SessionMetrics | null): LabelledValue[] {
  return [
    { label: "Questions", value: formatCount(data?.queries) },
    { label: "Saved answers reused", value: formatCount(data?.cache_hits) },
    { label: "Average time", value: formatDuration(data?.mean_latency_ms) },
    { label: "Estimated energy", value: formatEnergy(data?.energy_wh) },
  ];
}

function otherItems(data: SessionMetrics | null): LabelledValue[] {
  return [
    { label: "Small-model answers", value: formatCount(data?.small_answers) },
    { label: "Large-model answers", value: formatCount(data?.large_answers) },
    { label: "Retries with the large model", value: formatCount(data?.escalations) },
    { label: "Model calls", value: formatCount(data?.model_calls) },
    { label: "Input tokens", value: formatCount(data?.input_tokens) },
    { label: "Output tokens", value: formatCount(data?.output_tokens) },
    { label: "Prompt tokens removed", value: formatCount(data?.tokens_removed) },
  ];
}

interface SessionTotalsProps {
  metrics: Resource<SessionMetrics>;
}

export function SessionTotals({ metrics }: SessionTotalsProps) {
  return (
    <Card title="Totals since the app started">
      <div className="space-y-4">
        <StatTiles items={mainItems(metrics.data)} />
        {metrics.error && (
          <p className="text-sm text-red-800">Totals could not be loaded. {metrics.error.message}</p>
        )}
        <Disclosure summary="More totals">
          <ValueList items={otherItems(metrics.data)} />
        </Disclosure>
        <ClearCacheButton onCleared={() => void metrics.refresh()} />
      </div>
    </Card>
  );
}
