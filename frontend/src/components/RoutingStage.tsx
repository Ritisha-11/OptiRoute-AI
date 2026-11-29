import type { QueryOptions, QueryResponse, Strategy } from "../api/types";
import { formatScore } from "../format";
import { skipReason } from "../skipReason";
import { Stage } from "./Stage";
import { ValueList } from "./ValueList";

const STRATEGY_LABELS: Record<Strategy, string> = {
  direct: "direct and concise.",
  step_by_step: "step by step.",
  none: "none.",
};

interface RoutingStageProps {
  response: Pick<QueryResponse, "routing" | "strategy" | "source">;
  options: Pick<QueryOptions, "route" | "strategy">;
}

function describe({ response, options }: RoutingStageProps): string {
  const { routing, strategy, source } = response;
  if (source === "cache") return skipReason(true, source);
  const style =
    strategy === "none" && !options.strategy
      ? skipReason(false, source)
      : STRATEGY_LABELS[strategy];
  const choice = routing
    ? `Chose the ${routing.tier} model.`
    : `Model choice: ${skipReason(options.route, source)}`;
  return `${choice} Prompt style: ${style}`;
}

export function RoutingStage({ response, options }: RoutingStageProps) {
  const { routing } = response;
  return (
    <Stage title="3. Router and prompt strategy" outcome={describe({ response, options })}>
      {routing && (
        <>
          <ValueList
            items={[
              {
                label: "Estimated chance the small model fails",
                value: formatScore(routing.probability_large),
              },
            ]}
          />
          <p className="text-sm wrap-anywhere text-slate-700">Reason: {routing.reason}</p>
        </>
      )}
    </Stage>
  );
}
