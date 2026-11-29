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
      "1. Prompt optimizer",
      "2. Semantic cache",
      "3. Router and prompt strategy",
      "4. Answer validator",
      "5. Usage and energy",
    ]);
  });

  it("shows both prompts with their own token counts", () => {
    renderPipeline(modelResponse);
    const original = screen.getByText("Original prompt").closest("div");
    const optimized = screen.getByText("Optimized prompt").closest("div");
    within(stage("1. Prompt optimizer")).getByText("Shortened your prompt from 60 to 41 tokens.");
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
    within(stage("1. Prompt optimizer")).getByText(
      "Kept your original prompt because similarity is below the threshold.",
    );
    within(stage("1. Prompt optimizer")).getByText("Prompt used (unchanged)");
  });

  it("on a cache hit, shows the match and explains the later skipped stages", () => {
    renderPipeline(cacheHitResponse);
    within(stage("2. Semantic cache")).getByText("Reused a saved answer to a matching question.");
    within(stage("2. Semantic cache")).getByText("What is a list?");
    within(stage("2. Semantic cache")).getByText("0.97");
    expect(stage("3. Router and prompt strategy").textContent).toContain(
      "Not needed: a saved answer was reused.",
    );
    within(stage("4. Answer validator")).getByText("Not needed: a saved answer was reused.");
  });

  it("shows missing energy as a dash and labels it estimated", () => {
    renderPipeline(cacheHitResponse);
    const energy = within(stage("5. Usage and energy")).getByText("Energy (estimated)");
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
    for (const title of ["1. Prompt optimizer", "2. Semantic cache", "3. Router and prompt strategy", "4. Answer validator"]) {
      expect(stage(title).textContent).toContain("Turned off in Settings.");
    }
    expect(screen.queryByText(/because/)).toBeNull();
  });

  it("reports a lookup in an empty cache as a miss, not as skipped", () => {
    renderPipeline({
      ...modelResponse,
      cache: { hit: false, similarity: null, matched_prompt: null, checks: 0 },
    });
    expect(stage("2. Semantic cache").textContent).toContain("There were no saved answers yet.");
  });

  it("shows validation issues and escalation", () => {
    renderPipeline({
      ...modelResponse,
      source: "large",
      validation: { passed: false, issues: ["Answer is too short"], escalated: true },
    });
    within(stage("4. Answer validator")).getByText("Found a possible problem. This check can be wrong.");
    within(stage("4. Answer validator")).getByText("Answer is too short");
    within(stage("4. Answer validator")).getByText("Yes");
  });
});
