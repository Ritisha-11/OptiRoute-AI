import type { QueryResponse, Source } from "../api/types";
import { formatCount, formatDuration, formatEnergy } from "../format";
import { Card } from "./Card";
import { FormattedText } from "./FormattedText";
import { StatTiles } from "./StatTiles";

const SOURCE_LABELS: Record<Source, string> = {
  cache: "Reused a saved answer",
  small: "Answered by the small model",
  large: "Answered by the large model",
};

interface AnswerProps {
  response: Pick<QueryResponse, "answer" | "source" | "model" | "validation" | "metrics">;
}

export function Answer({ response }: AnswerProps) {
  const { answer, source, model, validation, metrics } = response;
  return (
    <Card title="Answer">
      <div className="space-y-4">
        <p className="text-sm wrap-anywhere">
          <span className="rounded-full bg-teal-100 px-3 py-1 font-medium text-teal-900">
            {SOURCE_LABELS[source]}
          </span>
          {model && <span className="ml-2 text-slate-600">{model}</span>}
        </p>
        <StatTiles
          items={[
            { label: "Time", value: formatDuration(metrics.latency_ms) },
            { label: "Model calls", value: formatCount(metrics.model_calls) },
            {
              label: "Tokens (input + output)",
              value: formatCount(metrics.input_tokens + metrics.output_tokens),
            },
            { label: "Estimated energy", value: formatEnergy(metrics.energy_wh) },
          ]}
        />
        {validation && !validation.passed && (
          <p className="rounded-md border border-amber-300 bg-amber-50 p-3 text-sm text-amber-950">
            <strong>Possible problem:</strong> {validation.issues.join("; ")}. This automatic check
            can be wrong.
          </p>
        )}
        {answer ? <FormattedText text={answer} /> : <p>The answer is empty.</p>}
      </div>
    </Card>
  );
}
