import { describe, expect, it, vi } from "vitest";

import { fetchHealth } from "./client";

function stubResponse(status: number, body: string): void {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(body, { status })));
}

describe("API error mapping", () => {
  it.each([
    [422, "invalid"],
    [503, "unavailable"],
    [500, "unexpected"],
  ])("maps status %i to %s and keeps the backend detail", async (status, kind) => {
    stubResponse(status, JSON.stringify({ detail: "from the backend" }));
    await expect(fetchHealth()).rejects.toMatchObject({ kind, message: "from the backend" });
  });

  it("reports the dev proxy's 502 as offline", async () => {
    stubResponse(502, JSON.stringify({ detail: "Backend not reachable" }));
    await expect(fetchHealth()).rejects.toMatchObject({ kind: "offline" });
  });

  it("reports a network failure as offline", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    await expect(fetchHealth()).rejects.toMatchObject({ kind: "offline" });
  });

  it("does not show a non-string detail to the user", async () => {
    stubResponse(422, JSON.stringify({ detail: [{ loc: ["body"], msg: "too long" }] }));
    await expect(fetchHealth()).rejects.toMatchObject({
      kind: "invalid",
      message: "The backend rejected the request as invalid.",
    });
  });

  it("rejects a successful response that is not JSON", async () => {
    stubResponse(200, "<html></html>");
    await expect(fetchHealth()).rejects.toMatchObject({ kind: "unexpected" });
  });
});
