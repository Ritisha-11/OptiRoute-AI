# HTTP API

Base URL: `http://localhost:8000`. All bodies are JSON. Errors use `{"detail": "message"}`.

## `POST /api/query`

Request (every option defaults to `true`):

```json
{
  "prompt": "string, 1 to 8000 characters",
  "options": {"optimize": true, "cache": true, "route": true, "strategy": true, "validate": true}
}
```

Response:

```json
{
  "answer": "string",
  "source": "cache | small | large",
  "model": "llama3.2:latest, or null on a cache hit",
  "optimization": {
    "original": "string", "optimized": "string",
    "original_tokens": 60, "optimized_tokens": 41,
    "similarity": 0.94, "applied": true,
    "reason": "string; explains why a rewrite was rejected, empty otherwise"
  },
  "cache": {"hit": false, "similarity": 0.41, "matched_prompt": null, "checks": 0},
  "routing": {"tier": "small | large", "probability_large": 0.23, "reason": "string"},
  "strategy": "direct | step_by_step | none",
  "validation": {"passed": true, "issues": ["string"], "escalated": false},
  "metrics": {
    "input_tokens": 70, "output_tokens": 95, "model_calls": 1,
    "latency_ms": 2100.5, "overhead_ms": 18.2,
    "energy_wh": 0.012, "energy_is_estimate": true
  }
}
```

`cache`, `routing` and `validation` are `null` when that stage did not run. When the cache ran but
was empty, `cache` is an object with a `null` similarity.
`optimization.reason` is set only when a shorter rewrite was rejected. `optimized` always holds the
text that was used. `validation` describes the final answer.
`cache.checks` is the number of large-model calls used to confirm possible cache matches.
`metrics` totals cover every model call made for the query, including cache checks and any
rejected small-model answer. `energy_wh` is `null` when no estimate is available.
Status 422: invalid request. Status 503: Ollama is unreachable or a model is missing.

## `GET /api/metrics`

Totals since the server started:

```json
{
  "queries": 12, "cache_hits": 3, "small_answers": 6, "large_answers": 3, "escalations": 1,
  "model_calls": 10, "input_tokens": 900, "output_tokens": 1500, "tokens_removed": 140,
  "mean_latency_ms": 1800.0, "energy_wh": 0.21
}
```

## `POST /api/cache/clear`

Response: `{"cleared": 5}`

## `GET /api/health`

Response: `{"status": "ok | degraded", "ollama": true, "models": {"small": "llama3.2:latest", "large": "qwen3:8b"}}`
