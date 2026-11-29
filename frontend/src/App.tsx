import { useState } from "react";

import { fetchHealth, fetchMetrics } from "./api/client";
import type { QueryRequest } from "./api/types";
import { HealthIndicator } from "./components/HealthIndicator";
import { Pipeline } from "./components/Pipeline";
import { QueryForm } from "./components/QueryForm";
import { QueryOutcome } from "./components/QueryOutcome";
import { SessionTotals } from "./components/SessionTotals";
import { Tabs } from "./components/Tabs";
import { usePolledResource } from "./hooks/usePolledResource";
import { useQueryRunner } from "./hooks/useQueryRunner";

type TabId = "answer" | "steps" | "totals";

export function App() {
  const [activeTab, setActiveTab] = useState<TabId>("answer");
  const health = usePolledResource(fetchHealth);
  const metrics = usePolledResource(fetchMetrics);
  const { state, run } = useQueryRunner(() => {
    void metrics.refresh();
    void health.refresh();
  });

  function handleRun(query: QueryRequest): void {
    setActiveTab("answer");
    void run(query);
  }

  const steps =
    state.status === "success" ? (
      <Pipeline response={state.response} options={state.options} />
    ) : (
      <p className="text-sm text-slate-600">The steps appear here after each answer.</p>
    );

  return (
    <div className="flex min-h-dvh flex-col bg-slate-50 text-slate-900 md:h-dvh">
      <header className="shrink-0 border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 py-2">
          <h1 className="text-lg font-semibold">OptiRoute AI</h1>
          <HealthIndicator health={health} />
        </div>
      </header>
      <main className="mx-auto grid w-full max-w-6xl gap-4 p-4 md:min-h-0 md:flex-1 md:grid-cols-[18rem_minmax(0,1fr)] md:grid-rows-[minmax(0,1fr)] lg:grid-cols-[22rem_minmax(0,1fr)]">
        <div className="min-w-0 md:overflow-y-auto">
          <QueryForm isRunning={state.status === "loading"} onRun={handleRun} />
        </div>
        <Tabs
          label="Results"
          activeId={activeTab}
          onChange={setActiveTab}
          tabs={[
            { id: "answer", label: "Answer", content: <QueryOutcome state={state} /> },
            { id: "steps", label: "Steps", content: steps },
            { id: "totals", label: "Totals", content: <SessionTotals metrics={metrics} /> },
          ]}
        />
      </main>
    </div>
  );
}
