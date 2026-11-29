import { fetchHealth, fetchMetrics } from "./api/client";
import { HealthIndicator } from "./components/HealthIndicator";
import { QueryForm } from "./components/QueryForm";
import { QueryOutcome } from "./components/QueryOutcome";
import { SessionTotals } from "./components/SessionTotals";
import { usePolledResource } from "./hooks/usePolledResource";
import { useQueryRunner } from "./hooks/useQueryRunner";

export function App() {
  const health = usePolledResource(fetchHealth);
  const metrics = usePolledResource(fetchMetrics);
  const { state, run } = useQueryRunner(() => {
    void metrics.refresh();
    void health.refresh();
  });

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-4">
          <h1 className="text-xl font-semibold">OptiRoute AI</h1>
          <HealthIndicator health={health} />
        </div>
      </header>
      <div className="mx-auto grid max-w-6xl gap-6 px-4 py-6 lg:grid-cols-[minmax(0,1fr)_18rem]">
        <main className="min-w-0 space-y-6">
          <QueryForm isRunning={state.status === "loading"} onRun={(query) => void run(query)} />
          <QueryOutcome state={state} />
        </main>
        <aside>
          <SessionTotals metrics={metrics} />
        </aside>
      </div>
    </div>
  );
}
