import { type CSSProperties, useState } from "react";

import { fetchHealth, fetchMetrics } from "./api/client";
import type { QueryRequest } from "./api/types";
import { Divider } from "./components/Divider";
import { HealthIndicator } from "./components/HealthIndicator";
import { Logo } from "./components/Logo";
import { Pipeline } from "./components/Pipeline";
import { QueryForm } from "./components/QueryForm";
import { QueryOutcome } from "./components/QueryOutcome";
import { SessionTotals } from "./components/SessionTotals";
import { Tabs } from "./components/Tabs";
import { DEFAULT_SIZES, useLayoutSizes } from "./hooks/useLayoutSizes";
import { usePolledResource } from "./hooks/usePolledResource";
import { useQueryRunner } from "./hooks/useQueryRunner";

type TabId = "answer" | "steps" | "totals";

export function App() {
  const [activeTab, setActiveTab] = useState<TabId>("answer");
  const { sizes, update } = useLayoutSizes();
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

  const sizeVariables = { "--left": `${sizes.left}%`, "--top": `${sizes.top}%` } as CSSProperties;

  const steps =
    state.status === "success" ? (
      <Pipeline response={state.response} options={state.options} />
    ) : (
      <p className="text-sm text-muted">The steps appear here after each answer.</p>
    );

  return (
    <div className="flex min-h-dvh flex-col bg-page text-ink md:h-dvh">
      <header className="shrink-0 border-b border-line bg-panel">
        <div className="flex flex-wrap items-center justify-between gap-2 px-4 py-2">
          <div className="flex items-center gap-3">
            <Logo />
            <div>
              <h1 className="text-lg leading-tight font-semibold">OptiRoute AI</h1>
              <p className="hidden text-xs text-muted md:block">
                Prompt optimization, caching and model routing
              </p>
            </div>
          </div>
          <div className="flex items-center gap-4">
            <button
              type="button"
              onClick={() => { update(DEFAULT_SIZES); }}
              className="hidden cursor-pointer rounded-md border border-edge px-3 py-1 text-sm hover:bg-raised md:block"
            >
              Reset layout
            </button>
            <HealthIndicator health={health} />
          </div>
        </div>
      </header>
      <main className="flex flex-col p-4 md:min-h-0 md:flex-1">
        <div
          style={sizeVariables}
          className="grid gap-4 md:min-h-0 md:flex-1 md:grid-cols-[var(--left)_1rem_minmax(0,1fr)] md:grid-rows-[minmax(0,1fr)] md:gap-0"
        >
          <QueryForm
            isRunning={state.status === "loading"}
            onRun={handleRun}
            divider={
              <Divider
                orientation="horizontal"
                label="Resize the question block"
                size={sizes.top}
                onResize={(top) => { update({ ...sizes, top }); }}
                onReset={() => { update({ ...sizes, top: DEFAULT_SIZES.top }); }}
              />
            }
          />
          <Divider
            orientation="vertical"
            label="Resize the left side"
            size={sizes.left}
            onResize={(left) => { update({ ...sizes, left }); }}
            onReset={() => { update({ ...sizes, left: DEFAULT_SIZES.left }); }}
          />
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
        </div>
      </main>
    </div>
  );
}
