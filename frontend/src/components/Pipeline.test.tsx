import { render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import type { QueryOptions, QueryResponse } from "../api/types";
import { DASH } from "../format";
import { cacheHitResponse, modelResponse } from "../test/fixtures";
import { Pipeline } from "./Pipeline";

const allOn: QueryOptions = {
  optimize: true,
  cache: true,
  route: true,
  strategy: true,
  validate: true,
};
const allOff: QueryOptions = {
  optimize: false,
  cache: false,
  route: false,
  strategy: false,
  validate: false,
};

function renderPipeline(response: QueryResponse, options = allOn): void {
  render(<Pipeline response={response} options={options} />);
}

function stage(title: string): HTMLElement {
  const item = screen.getByRole("heading", { name: title }).closest("li");
  if (!item) throw new Error(`No stage named ${title}`);
  return item;
}

describe("Pipeline", () => {
  it("shows the stages in pipeline order", () => {
    renderPipeline(modelResponse);
    const titles = screen.getAllByRole("heading", { level: 3 }).map((node) => node.textContent);
    expect(titles).toEqual([
      "Optimization",
      "Cache",
      "Routing + Strategy",
      "Validation",
      "Monitoring",
    ]);
  });

  it("shows both prompts with their own token counts", () => {
    renderPipeline(modelResponse);
    const original = screen.getByText("Original prompt").closest("div");
    const optimized = screen.getByText("Optimized prompt").closest("div");
    expect(original?.textContent).toContain("60 tokensPlease kindly explain lists");
    expect(optimized?.textContent).toContain("41 tokensExplain lists");
  });

  it("says why a rewrite was rejected", () => {
    renderPipeline({
      ...modelResponse,
      optimization: {
        ...modelResponse.optimization,
        applied: false,
        reason: "similarity is below the threshold",
      },
    });
    within(stage("Optimization")).getByText(
      "Rewrite rejected: similarity is below the threshold",
    );
    within(stage("Optimization")).getByText("Prompt used (unchanged)");
  });

  it("on a cache hit, shows the match and explains the later skipped stages", () => {
    renderPipeline(cacheHitResponse);
    within(stage("Cache")).getByText("Hit: a stored answer was reused.");
    within(stage("Cache")).getByText("What is a list?");
    within(stage("Cache")).getByText("0.97");
    expect(stage("Routing + Strategy").textContent).toContain(
      "Strategy: Skipped: the answer came from the cache.",
    );
    within(stage("Validation")).getByText("Skipped: the answer came from the cache.");
  });

  it("shows missing energy as a dash and labels it estimated", () => {
    renderPipeline(cacheHitResponse);
    const energy = within(stage("Monitoring")).getByText("Energy (estimated)");
    expect(energy.nextElementSibling?.textContent).toBe(DASH);
  });

  it("says each stage was turned off and does not call a disabled rewrite rejected", () => {
    renderPipeline(
      {
        ...modelResponse,
        optimization: { ...modelResponse.optimization, applied: false, reason: "disabled" },
        cache: null,
        routing: null,
        strategy: "none",
        validation: null,
      },
      allOff,
    );
    for (const title of ["Optimization", "Cache", "Routing + Strategy", "Validation"]) {
      expect(stage(title).textContent).toContain("Skipped: turned off for this query.");
    }
    expect(screen.queryByText(/rejected/)).toBeNull();
  });

  it("reports a lookup in an empty cache as a miss, not as skipped", () => {
    renderPipeline({
      ...modelResponse,
      cache: { hit: false, similarity: null, matched_prompt: null, checks: 0 },
    });
    expect(stage("Cache").textContent).toContain("Miss: the cache was empty.");
  });

  it("shows validation issues and escalation", () => {
    renderPipeline({
      ...modelResponse,
      source: "large",
      validation: { passed: false, issues: ["Answer is too short"], escalated: true },
    });
    within(stage("Validation")).getByText("Did not pass.");
    within(stage("Validation")).getByText("Answer is too short");
    within(stage("Validation")).getByText("Yes");
  });
});
