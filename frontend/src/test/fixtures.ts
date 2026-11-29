import type { Health, QueryResponse, SessionMetrics } from "../api/types";

export const modelResponse: QueryResponse = {
  answer: "A list is mutable.",
  source: "small",
  model: "llama3.2:latest",
  optimization: {
    original: "Please kindly explain lists",
    optimized: "Explain lists",
    original_tokens: 60,
    optimized_tokens: 41,
    similarity: 0.94,
    applied: true,
    reason: "",
  },
  cache: { hit: false, similarity: 0.41, matched_prompt: null, checks: 0 },
  routing: { tier: "small", probability_large: 0.23, reason: "Short factual prompt." },
  strategy: "direct",
  validation: { passed: true, issues: [], escalated: false },
  metrics: {
    input_tokens: 70,
    output_tokens: 95,
    model_calls: 1,
    latency_ms: 2100.5,
    overhead_ms: 18.2,
    energy_wh: 0.012,
    energy_is_estimate: true,
  },
};

export const cacheHitResponse: QueryResponse = {
  ...modelResponse,
  source: "cache",
  model: null,
  cache: { hit: true, similarity: 0.97, matched_prompt: "What is a list?", checks: 0 },
  routing: null,
  strategy: "none",
  validation: null,
  metrics: {
    ...modelResponse.metrics,
    input_tokens: 0,
    output_tokens: 0,
    model_calls: 0,
    energy_wh: null,
  },
};

export const sessionMetrics: SessionMetrics = {
  queries: 12,
  cache_hits: 3,
  small_answers: 6,
  large_answers: 3,
  escalations: 1,
  model_calls: 10,
  input_tokens: 900,
  output_tokens: 1500,
  tokens_removed: 140,
  mean_latency_ms: 1800,
  energy_wh: 0.21,
};

export const health: Health = {
  status: "ok",
  ollama: true,
  models: { small: "llama3.2:latest", large: "qwen3:8b" },
};
