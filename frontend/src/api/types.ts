export interface QueryOptions {
  optimize: boolean;
  cache: boolean;
  route: boolean;
  strategy: boolean;
  validate: boolean;
}

export interface QueryRequest {
  prompt: string;
  options: QueryOptions;
}

export type Tier = "small" | "large";
export type Source = "cache" | Tier;
export type Strategy = "direct" | "step_by_step" | "none";

export interface Optimization {
  original: string;
  optimized: string;
  original_tokens: number;
  optimized_tokens: number;
  similarity: number;
  applied: boolean;
  reason: string;
}

export interface CacheResult {
  hit: boolean;
  similarity: number | null;
  matched_prompt: string | null;
  checks: number;
}

export interface Routing {
  tier: Tier;
  probability_large: number;
  reason: string;
}

export interface Validation {
  passed: boolean;
  issues: string[];
  escalated: boolean;
}

export interface QueryMetrics {
  input_tokens: number;
  output_tokens: number;
  model_calls: number;
  latency_ms: number;
  overhead_ms: number;
  energy_wh: number | null;
  energy_is_estimate: boolean;
}

export interface QueryResponse {
  answer: string;
  source: Source;
  model: string | null;
  optimization: Optimization;
  cache: CacheResult | null;
  routing: Routing | null;
  strategy: Strategy;
  validation: Validation | null;
  metrics: QueryMetrics;
}

export interface SessionMetrics {
  queries: number;
  cache_hits: number;
  small_answers: number;
  large_answers: number;
  escalations: number;
  model_calls: number;
  input_tokens: number;
  output_tokens: number;
  tokens_removed: number;
  mean_latency_ms: number;
  energy_wh: number;
}

export interface ClearCacheResponse {
  cleared: number;
}

export interface Health {
  status: "ok" | "degraded";
  ollama: boolean;
  models: Record<Tier, string>;
}
