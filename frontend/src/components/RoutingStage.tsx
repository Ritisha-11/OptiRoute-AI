import type { QueryOptions, QueryResponse, Strategy } from "../api/types";
import { formatScore } from "../format";
import { skipReason } from "../skipReason";
import { Stage } from "./Stage";
import { ValueList } from "./ValueList";

const STRATEGY_LABELS: Record<Strategy, string> = {
  direct: "Direct",
  step_by_step: "Step by step",
  none: "None",
};

interface RoutingStageProps {
  response: Pick<QueryResponse, "routing" | "strategy" | "source">;
  options: Pick<QueryOptions, "route" | "strategy">;
}

function describeStrategy(
  { strategy, source }: RoutingStageProps["response"],
  enabled: boolean,
): string {
  if (strategy === "none" && (!enabled || source === "cache")) return skipReason(enabled, source);
  return STRATEGY_LABELS[strategy];
}

export function RoutingStage({ response, options }: RoutingStageProps) {
  const { routing, source } = response;
  const outcome = routing
    ? `Routed to the ${routing.tier} model. ${routing.reason}`
    : `Routing: ${skipReason(options.route, source)}`;
  return (
    <Stage title="Routing + Strategy" outcome={outcome}>
      {routing && (
        <ValueList
          items={[
            { label: "Probability of large", value: formatScore(routing.probability_large) },
          ]}
        />
      )}
      <p className="text-sm text-slate-700">
        Strategy: {describeStrategy(response, options.strategy)}
      </p>
    </Stage>
  );
}
