import type { QueryResponse, Source } from "../api/types";
import { formatCount, formatDuration, formatEnergy } from "../format";
import { FormattedText } from "./FormattedText";
import { StatTiles } from "./StatTiles";

const SOURCE_LABELS: Record<Source, string> = {
  cache: "Reused a saved answer",
  small: "Answered by the small model",
  large: "Answered by the large model",
};

const SOURCE_COLORS: Record<Source, string> = {
  cache: "bg-accent/15 text-accent",
  small: "bg-sky-400/15 text-sky-300",
  large: "bg-indigo-400/20 text-indigo-200",
};

interface AnswerProps {
  response: Pick<QueryResponse, "answer" | "source" | "model" | "validation" | "metrics">;
}

export function Answer({ response }: AnswerProps) {
  const { answer, source, model, validation, metrics } = response;
  return (
    <div className="space-y-4">
      <p className="text-sm wrap-anywhere">
        <span className={`rounded-full px-3 py-1 font-medium ${SOURCE_COLORS[source]}`}>
          {SOURCE_LABELS[source]}
        </span>
        {model && <span className="ml-2 text-muted">{model}</span>}
      </p>
      <StatTiles
        items={[
          { label: "Time", value: formatDuration(metrics.latency_ms) },
          { label: "Model calls", value: formatCount(metrics.model_calls) },
          {
            label: "Total tokens",
            value: formatCount(metrics.input_tokens + metrics.output_tokens),
          },
          { label: "Estimated energy", value: formatEnergy(metrics.energy_wh) },
        ]}
      />
      {validation && !validation.passed && (
        <p className="rounded-md border border-warning/50 bg-warning/10 p-3 text-sm text-warning">
          <strong>Possible problem:</strong> {validation.issues.join("; ")}. This automatic check
          can be wrong.
        </p>
      )}
      {answer ? <FormattedText text={answer} /> : <p>The answer is empty.</p>}
    </div>
  );
}
