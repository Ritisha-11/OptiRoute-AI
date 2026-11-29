import type { SessionMetrics } from "../api/types";
import { formatCount, formatEnergy, formatMilliseconds } from "../format";
import type { Resource } from "../hooks/usePolledResource";
import { Card } from "./Card";
import { ClearCacheButton } from "./ClearCacheButton";
import { type LabelledValue, ValueList } from "./ValueList";

function toItems(data: SessionMetrics | null): LabelledValue[] {
  return [
    { label: "Queries", value: formatCount(data?.queries) },
    { label: "Cache hits", value: formatCount(data?.cache_hits) },
    { label: "Small-model answers", value: formatCount(data?.small_answers) },
    { label: "Large-model answers", value: formatCount(data?.large_answers) },
    { label: "Escalations", value: formatCount(data?.escalations) },
    { label: "Model calls", value: formatCount(data?.model_calls) },
    { label: "Input tokens", value: formatCount(data?.input_tokens) },
    { label: "Output tokens", value: formatCount(data?.output_tokens) },
    { label: "Tokens removed", value: formatCount(data?.tokens_removed) },
    { label: "Mean latency", value: formatMilliseconds(data?.mean_latency_ms) },
    { label: "Energy (estimated)", value: formatEnergy(data?.energy_wh) },
  ];
}

interface SessionTotalsProps {
  metrics: Resource<SessionMetrics>;
}

export function SessionTotals({ metrics }: SessionTotalsProps) {
  return (
    <Card title="Session totals">
      <div className="space-y-4">
        <p className="text-xs text-slate-600">Since the backend started.</p>
        <ValueList items={toItems(metrics.data)} />
        {metrics.error && (
          <p className="text-sm text-red-800">Totals could not be loaded. {metrics.error.message}</p>
        )}
        <ClearCacheButton onCleared={() => void metrics.refresh()} />
      </div>
    </Card>
  );
}
