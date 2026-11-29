import type { QueryMetrics } from "../api/types";
import { formatCount, formatDuration, formatEnergy } from "../format";
import { Stage } from "./Stage";
import { ValueList } from "./ValueList";

interface MonitoringStageProps {
  metrics: QueryMetrics;
}

export function MonitoringStage({ metrics }: MonitoringStageProps) {
  return (
    <Stage title="5. Usage and energy" outcome="Totals for this question, including every model call.">
      <ValueList
        items={[
          { label: "Input tokens", value: formatCount(metrics.input_tokens) },
          { label: "Output tokens", value: formatCount(metrics.output_tokens) },
          { label: "Model calls", value: formatCount(metrics.model_calls) },
          { label: "Time", value: formatDuration(metrics.latency_ms) },
          { label: "Time outside model calls", value: formatDuration(metrics.overhead_ms) },
          { label: "Energy (estimated)", value: formatEnergy(metrics.energy_wh) },
        ]}
      />
    </Stage>
  );
}
