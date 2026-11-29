import { ApiError, errorFromStatus, offlineError } from "./errors";
import type {
  ClearCacheResponse,
  Health,
  QueryRequest,
  QueryResponse,
  SessionMetrics,
} from "./types";

export const MAX_PROMPT_LENGTH = 8000;

async function send(path: string, init?: RequestInit): Promise<Response> {
  try {
    return await fetch(path, init);
  } catch {
    throw offlineError();
  }
}

async function readJson(response: Response): Promise<unknown> {
  try {
    return await response.json();
  } catch {
    return null;
  }
}

function readDetail(body: unknown): string | null {
  if (typeof body !== "object" || body === null || !("detail" in body)) return null;
  return typeof body.detail === "string" ? body.detail : null;
}

async function request(path: string, init?: RequestInit): Promise<unknown> {
  const response = await send(path, init);
  const body = await readJson(response);
  if (!response.ok) throw errorFromStatus(response.status, readDetail(body));
  if (body === null) {
    throw new ApiError("unexpected", "The backend returned a response that is not valid JSON.");
  }
  return body;
}

export async function runQuery(query: QueryRequest): Promise<QueryResponse> {
  const body = await request("/api/query", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(query),
  });
  return body as QueryResponse;
}

export async function fetchMetrics(): Promise<SessionMetrics> {
  return (await request("/api/metrics")) as SessionMetrics;
}

export async function clearCache(): Promise<ClearCacheResponse> {
  return (await request("/api/cache/clear", { method: "POST" })) as ClearCacheResponse;
}

export async function fetchHealth(): Promise<Health> {
  return (await request("/api/health")) as Health;
}
