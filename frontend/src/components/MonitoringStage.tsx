import type { QueryMetrics } from "../api/types";
import { formatCount, formatEnergy, formatMilliseconds } from "../format";
import { Stage } from "./Stage";
import { ValueList } from "./ValueList";

interface MonitoringStageProps {
  metrics: QueryMetrics;
}

export function MonitoringStage({ metrics }: MonitoringStageProps) {
  return (
    <Stage title="Monitoring" outcome="Totals for every model call made for this query.">
      <ValueList
        items={[
          { label: "Input tokens", value: formatCount(metrics.input_tokens) },
          { label: "Output tokens", value: formatCount(metrics.output_tokens) },
          { label: "Model calls", value: formatCount(metrics.model_calls) },
          { label: "Latency", value: formatMilliseconds(metrics.latency_ms) },
          { label: "Pipeline overhead", value: formatMilliseconds(metrics.overhead_ms) },
          { label: "Energy (estimated)", value: formatEnergy(metrics.energy_wh) },
        ]}
      />
    </Stage>
  );
}
