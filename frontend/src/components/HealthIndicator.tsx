import type { Health } from "../api/types";
import type { Resource } from "../hooks/usePolledResource";

interface HealthIndicatorProps {
  health: Pick<Resource<Health>, "data" | "error">;
}

interface HealthSummary {
  text: string;
  dotClass: string;
}

function summarize({ data, error }: HealthIndicatorProps["health"]): HealthSummary {
  if (error?.kind === "offline") return { text: "Backend not running", dotClass: "bg-red-600" };
  if (error) return { text: "Health check failed", dotClass: "bg-red-600" };
  if (!data) return { text: "Checking backend", dotClass: "bg-slate-400" };
  if (!data.ollama) return { text: "Degraded: Ollama is unreachable", dotClass: "bg-amber-500" };
  if (data.status === "degraded") return { text: "Degraded", dotClass: "bg-amber-500" };
  return { text: "Ready", dotClass: "bg-green-600" };
}

export function HealthIndicator({ health }: HealthIndicatorProps) {
  const { text, dotClass } = summarize(health);
  return (
    <div className="text-sm">
      <p role="status" className="flex items-center gap-2 font-medium">
        <span aria-hidden="true" className={`size-2.5 shrink-0 rounded-full ${dotClass}`} />
        {text}
      </p>
      {health.data && (
        <p className="text-xs wrap-anywhere text-slate-600">
          Small: {health.data.models.small} | Large: {health.data.models.large}
        </p>
      )}
    </div>
  );
}
