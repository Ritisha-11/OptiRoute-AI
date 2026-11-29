"""HTTP API. The contract is documented in docs/API.md."""

from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from dataclasses import asdict, dataclass
from threading import Lock
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator

from optiroute.config import Settings, load_settings
from optiroute.llm import LLMClient, LLMUnavailableError, OllamaClient
from optiroute.pipeline import Pipeline, PipelineOptions, PipelineResult, build_pipeline


class QueryOptions(BaseModel):
    optimize: bool = True
    cache: bool = True
    route: bool = True
    strategy: bool = True
    validate_answer: bool = Field(default=True, alias="validate")


class QueryRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=8000)
    options: QueryOptions = Field(default_factory=QueryOptions)

    @field_validator("prompt")
    @classmethod
    def reject_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("prompt must not be blank")
        return value


@dataclass
class SessionTotals:
    queries: int = 0
    cache_hits: int = 0
    small_answers: int = 0
    large_answers: int = 0
    escalations: int = 0
    model_calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    tokens_removed: int = 0
    latency_ms: float = 0.0
    energy_wh: float | None = None

    def add(self, result: PipelineResult) -> None:
        metrics, optimization = result.metrics, result.optimization
        self.queries += 1
        self.cache_hits += result.source == "cache"
        self.small_answers += result.source == "small"
        self.large_answers += result.source == "large"
        self.escalations += result.escalated
        self.model_calls += metrics.model_calls
        self.input_tokens += metrics.input_tokens
        self.output_tokens += metrics.output_tokens
        self.tokens_removed += optimization.original_tokens - optimization.optimized_tokens
        self.latency_ms += metrics.latency_ms
        if metrics.energy_wh is not None:
            self.energy_wh = (self.energy_wh or 0.0) + metrics.energy_wh

    def as_response(self) -> dict[str, Any]:
        body = asdict(self)
        total_latency = body.pop("latency_ms")
        body["mean_latency_ms"] = total_latency / self.queries if self.queries else 0.0
        return body


def serialize(result: PipelineResult) -> dict[str, Any]:
    body = asdict(result)
    escalated = body.pop("escalated")
    del body["stored"]
    if body["cache"]:
        del body["cache"]["answer"]
    if body["validation"]:
        body["validation"]["escalated"] = escalated
    del body["metrics"]["small_seconds"], body["metrics"]["large_seconds"]
    body["metrics"]["energy_is_estimate"] = True
    return body


def create_app(
    settings: Settings | None = None,
    pipeline_factory: Callable[[Settings], Pipeline] = build_pipeline,
    llm: LLMClient | None = None,
) -> FastAPI:
    config = settings or load_settings()
    health_client = llm or OllamaClient(config)
    totals = SessionTotals()
    # Local inference gains nothing from overlap, and the cache is not thread-safe.
    lock = Lock()
    pipelines: list[Pipeline] = []

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        pipelines.append(pipeline_factory(config))
        yield
        pipelines.clear()

    app = FastAPI(title="OptiRoute AI", lifespan=lifespan)

    @app.exception_handler(RequestValidationError)
    def invalid_request(_: Request, error: RequestValidationError) -> JSONResponse:
        messages = "; ".join(str(item["msg"]) for item in error.errors())
        return JSONResponse(status_code=422, content={"detail": messages})

    @app.post("/api/query")
    def query(request: QueryRequest) -> dict[str, Any]:
        selected = request.options
        options = PipelineOptions(
            optimize=selected.optimize,
            cache=selected.cache,
            route=selected.route,
            strategy=selected.strategy,
            validate=selected.validate_answer,
        )
        with lock:
            try:
                result = pipelines[0].run(request.prompt, options)
            except LLMUnavailableError as error:
                raise HTTPException(status_code=503, detail=str(error)) from error
            totals.add(result)
        return serialize(result)

    @app.get("/api/metrics")
    def metrics() -> dict[str, Any]:
        with lock:
            return totals.as_response()

    @app.post("/api/cache/clear")
    def clear_cache() -> dict[str, int]:
        with lock:
            return {"cleared": pipelines[0].cache.clear()}

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        models = {"small": config.small_model, "large": config.large_model}
        try:
            available = health_client.available_models()
        except LLMUnavailableError:
            return {"status": "degraded", "ollama": False, "models": models}
        ready = set(models.values()) <= available
        return {"status": "ok" if ready else "degraded", "ollama": True, "models": models}

    return app
