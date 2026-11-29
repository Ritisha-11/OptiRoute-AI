import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { App } from "./App";
import { health, modelResponse, sessionMetrics } from "./test/fixtures";

const fetchMock = vi.fn<(path: string, init?: RequestInit) => Promise<Response>>();
let queryReply: () => Promise<Response>;

function json(body: unknown, status = 200): Promise<Response> {
  return Promise.resolve(new Response(JSON.stringify(body), { status }));
}

function callsTo(path: string): number {
  return fetchMock.mock.calls.filter(([calledPath]) => calledPath === path).length;
}

function runPrompt(prompt: string): void {
  fireEvent.change(screen.getByRole("textbox", { name: "Question" }), { target: { value: prompt } });
  fireEvent.click(screen.getByRole("button", { name: "Ask" }));
}

beforeEach(() => {
  localStorage.clear();
  queryReply = () => json(modelResponse);
  fetchMock.mockReset();
  fetchMock.mockImplementation((path) => {
    switch (path) {
      case "/api/query":
        return queryReply();
      case "/api/metrics":
        return json(sessionMetrics);
      case "/api/health":
        return json(health);
      case "/api/cache/clear":
        return json({ cleared: 5 });
      default:
        return Promise.reject(new Error(`Unexpected request to ${path}`));
    }
  });
  vi.stubGlobal("fetch", fetchMock);
});

describe("App", () => {
  it("sends the prompt with the chosen options, then refreshes the totals", async () => {
    render(<App />);
    await screen.findByText("Ready");
    const metricsCallsBefore = callsTo("/api/metrics");

    fireEvent.click(screen.getByRole("switch", { name: "Semantic cache" }));
    runPrompt("Explain lists");

    await screen.findByText(modelResponse.answer);
    const queryCall = fetchMock.mock.calls.find(([path]) => path === "/api/query");
    expect(JSON.parse(queryCall?.[1]?.body as string)).toEqual({
      prompt: "Explain lists",
      options: { optimize: true, cache: false, route: true, strategy: true, validate: true },
    });
    await waitFor(() => { expect(callsTo("/api/metrics")).toBe(metricsCallsBefore + 1); });
  });

  it("blocks a second run while loading", async () => {
    let finish: (response: Response) => void = () => undefined;
    queryReply = () => new Promise((resolve) => { finish = resolve; });
    render(<App />);
    runPrompt("Explain lists");

    await screen.findByText(/This can take 40 seconds/);
    expect(screen.getByRole("button", { name: "Working" })).toHaveProperty("disabled", true);

    finish(await json(modelResponse));
    await screen.findByText(modelResponse.answer);
    expect(screen.queryByText(/This can take 40 seconds/)).toBeNull();
  });

  it("renders HTML in the answer as plain text", async () => {
    const answer = '<img src="x" alt="injected"><b>bold</b>';
    queryReply = () => json({ ...modelResponse, answer });
    render(<App />);
    runPrompt("Explain lists");

    const badge = await screen.findByText("Answered by the small model");
    expect(badge.closest("[role=tabpanel]")?.textContent).toContain(answer);
    expect(screen.queryByRole("img")).toBeNull();
  });

  it("formats Markdown and formulas but does not load images", async () => {
    const answer = "**Total**\n\n$$\nx^2\n$$\n\n![tracker](https://example.com/a.png)";
    queryReply = () => json({ ...modelResponse, answer });
    const { container } = render(<App />);
    runPrompt("Explain lists");

    expect((await screen.findByText("Total")).tagName).toBe("STRONG");
    expect(container.querySelector(".katex-display")).not.toBeNull();
    expect(container.querySelector("img")).toBeNull();
  });

  it("warns about a flagged answer above the answer text", async () => {
    const validation = { passed: false, issues: ["answer was cut off"], escalated: false };
    queryReply = () => json({ ...modelResponse, validation });
    render(<App />);
    runPrompt("Explain lists");

    const warning = (await screen.findByText("Possible problem:")).closest("p");
    expect(warning?.textContent).toContain("answer was cut off");
    const answer = screen.getByText(modelResponse.answer);
    expect(warning?.compareDocumentPosition(answer)).toBe(Node.DOCUMENT_POSITION_FOLLOWING);
  });

  it.each([
    [422, "Invalid request"],
    [503, "Model not available"],
    [502, "Backend not running"],
  ])("shows a clear error for status %i", async (status, title) => {
    queryReply = () => json({ detail: "details" }, status);
    render(<App />);
    runPrompt("Explain lists");

    expect((await screen.findByRole("alert")).textContent).toContain(title);
  });

  it("shows dashes instead of totals when the backend is not running", async () => {
    fetchMock.mockRejectedValue(new TypeError("Failed to fetch"));
    render(<App />);

    await screen.findByText("Backend not running");
    await screen.findByText(/Totals could not be loaded/);
    expect(screen.getAllByText("—")).toHaveLength(Object.keys(sessionMetrics).length);
  });

  it("shows one tab at a time and returns to the answer for each new question", async () => {
    render(<App />);
    fireEvent.click(screen.getByRole("tab", { name: "Totals" }));
    expect(screen.getAllByRole("tabpanel")).toEqual([
      screen.getByRole("tabpanel", { name: "Totals" }),
    ]);

    runPrompt("Explain lists");
    const panel = screen.getByRole("tabpanel", { name: "Answer" });
    await waitFor(() => { expect(panel.textContent).toContain(modelResponse.answer); });

    fireEvent.click(screen.getByRole("tab", { name: "Steps" }));
    screen.getByRole("heading", { name: "2. Semantic cache" });
  });

  it("moves between tabs with the arrow keys", () => {
    render(<App />);
    fireEvent.keyDown(screen.getByRole("tab", { name: "Answer" }), { key: "ArrowLeft" });

    const totals = screen.getByRole("tab", { name: "Totals", selected: true });
    expect(document.activeElement).toBe(totals);
  });

  it("resizes a block, remembers its size and resets it", () => {
    const divider = () => screen.getByRole("separator", { name: "Resize the left side" });
    const { unmount } = render(<App />);
    fireEvent.keyDown(divider(), { key: "ArrowRight" });
    expect(divider().getAttribute("aria-valuenow")).toBe("34");

    unmount();
    render(<App />);
    expect(divider().getAttribute("aria-valuenow")).toBe("34");

    fireEvent.click(screen.getByRole("button", { name: "Reset layout" }));
    expect(divider().getAttribute("aria-valuenow")).toBe("32");
  });

  it.each([
    ["not JSON", "32"],
    ['{"left": 500, "top": "tall"}', "75"],
  ])("handles invalid saved sizes: %s", (saved, expectedLeft) => {
    localStorage.setItem("optiroute-layout", saved);
    render(<App />);
    const size = (name: string) =>
      screen.getByRole("separator", { name }).getAttribute("aria-valuenow");
    expect(size("Resize the left side")).toBe(expectedLeft);
    expect(size("Resize the question block")).toBe("45");
  });

  it("clears the cache and reports the backend's count", async () => {
    render(<App />);
    fireEvent.click(screen.getByRole("tab", { name: "Totals" }));
    fireEvent.click(screen.getByRole("button", { name: "Clear saved answers" }));

    await screen.findByText("Saved answers cleared: 5");
  });
});
