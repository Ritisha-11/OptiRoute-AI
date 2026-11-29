"""The full query pipeline."""

import time
from dataclasses import dataclass
from typing import Literal

from optiroute.cache import CacheLookup, SemanticCache
from optiroute.config import POWER_PATH, ROUTER_PATH, Settings
from optiroute.embeddings import SentenceEmbedder
from optiroute.energy import PowerProfile
from optiroute.llm import Generation, LLMClient, OllamaClient
from optiroute.matching import compare_questions
from optiroute.optimizer import OptimizationResult, PromptOptimizer
from optiroute.router import LearnedRouter, Router, RoutingDecision, Tier
from optiroute.strategy import Strategy, strategy_for, system_prompt
from optiroute.tokens import load_token_counter
from optiroute.validator import ValidationResult, validate


@dataclass(frozen=True)
class PipelineOptions:
    optimize: bool = True
    cache: bool = True
    route: bool = True
    strategy: bool = True
    validate: bool = True
    default_tier: Tier = "large"
    fixed_strategy: Strategy = "none"


@dataclass(frozen=True)
class QueryMetrics:
    input_tokens: int
    output_tokens: int
    model_calls: int
    latency_ms: float
    overhead_ms: float
    small_seconds: float
    large_seconds: float
    energy_wh: float | None


@dataclass(frozen=True)
class PipelineResult:
    answer: str
    source: Literal["cache", "small", "large"]
    model: str | None
    optimization: OptimizationResult
    cache: CacheLookup | None
    routing: RoutingDecision | None
    strategy: Strategy
    validation: ValidationResult | None
    escalated: bool
    stored: bool
    metrics: QueryMetrics


class Pipeline:
    def __init__(
        self,
        settings: Settings,
        llm: LLMClient,
        optimizer: PromptOptimizer,
        cache: SemanticCache,
        router: Router,
        power: PowerProfile | None,
    ) -> None:
        self._models: dict[Tier, str] = {
            "small": settings.small_model,
            "large": settings.large_model,
        }
        self._llm = llm
        self._optimizer = optimizer
        self.cache = cache
        self._router = router
        self._power = power

    def run(self, prompt: str, options: PipelineOptions, instruction: str = "") -> PipelineResult:
        """Answer a prompt. The instruction is sent to the model but never optimized or cached."""
        start = time.perf_counter()
        optimization = self._optimizer.optimize(prompt) if options.optimize else None
        text = optimization.optimized if optimization else prompt
        calls: list[tuple[Tier, Generation]] = []

        def same_question(stored: str, asked: str) -> bool:
            # The small model rejected every paraphrase on the development data.
            matches, check = compare_questions(self._llm, self._models["large"], stored, asked)
            calls.append(("large", check))
            return matches

        lookup = self.cache.lookup(text, same_question) if options.cache else None
        if lookup and lookup.answer is not None:
            return self._result(
                start, prompt, optimization, lookup, answer=lookup.answer, calls=calls
            )

        decision = self._router.route(text) if options.route or options.strategy else None
        tier = decision.tier if decision and options.route else options.default_tier
        strategy: Strategy = (
            strategy_for(decision.tier) if decision and options.strategy else options.fixed_strategy
        )
        calls.append((tier, self._generate(tier, text, strategy, instruction)))
        validation = validate(calls[-1][1]) if options.validate else None
        escalated = bool(options.route and tier == "small" and validation and not validation.passed)
        if escalated:
            strategy = "step_by_step" if options.strategy else options.fixed_strategy
            calls.append(("large", self._generate("large", text, strategy, instruction)))
            validation = validate(calls[-1][1])

        answer = calls[-1][1].text
        # A bad answer must never be reused, even when validation is turned off.
        final_check = validation or validate(calls[-1][1])
        stored = options.cache and final_check.passed
        if stored:
            self.cache.store(text, answer)
        return self._result(
            start,
            prompt,
            optimization,
            lookup,
            answer=answer,
            calls=calls,
            answered_by=calls[-1][0],
            routing=decision if options.route else None,
            strategy=strategy,
            validation=validation,
            escalated=escalated,
            stored=stored,
        )

    def _generate(
        self, tier: Tier, prompt: str, strategy: Strategy, instruction: str
    ) -> Generation:
        return self._llm.generate(self._models[tier], prompt, system_prompt(strategy, instruction))

    def _result(
        self,
        start: float,
        prompt: str,
        optimization: OptimizationResult | None,
        lookup: CacheLookup | None,
        *,
        answer: str,
        calls: list[tuple[Tier, Generation]],
        answered_by: Tier | None = None,
        routing: RoutingDecision | None = None,
        strategy: Strategy = "none",
        validation: ValidationResult | None = None,
        escalated: bool = False,
        stored: bool = False,
    ) -> PipelineResult:
        return PipelineResult(
            answer=answer,
            source=answered_by or "cache",
            model=self._models[answered_by] if answered_by else None,
            optimization=optimization or self._optimizer.unchanged(prompt),
            cache=lookup,
            routing=routing,
            strategy=strategy,
            validation=validation,
            escalated=escalated,
            stored=stored,
            metrics=self._metrics(calls, time.perf_counter() - start),
        )

    def _metrics(self, calls: list[tuple[Tier, Generation]], elapsed: float) -> QueryMetrics:
        seconds: dict[Tier, float] = {"small": 0.0, "large": 0.0}
        for tier, generation in calls:
            seconds[tier] += generation.seconds
        overhead = max(0.0, elapsed - sum(seconds.values()))
        return QueryMetrics(
            input_tokens=sum(generation.input_tokens for _, generation in calls),
            output_tokens=sum(generation.output_tokens for _, generation in calls),
            model_calls=len(calls),
            latency_ms=elapsed * 1000,
            overhead_ms=overhead * 1000,
            small_seconds=seconds["small"],
            large_seconds=seconds["large"],
            energy_wh=self._power.energy_wh(seconds, overhead) if self._power else None,
        )


def build_pipelines(settings: Settings, count: int, router: Router | None = None) -> list[Pipeline]:
    """Build pipelines that share every component except the cache."""
    embedder = SentenceEmbedder(settings)
    llm = OllamaClient(settings)
    optimizer = PromptOptimizer(
        embedder, load_token_counter(settings), settings.min_optimization_similarity
    )
    shared_router = router or LearnedRouter.load(ROUTER_PATH, settings.router_threshold)
    power = PowerProfile.load(POWER_PATH)
    return [
        Pipeline(
            settings=settings,
            llm=llm,
            optimizer=optimizer,
            cache=SemanticCache(embedder, settings.cache_threshold, settings.cache_candidates),
            router=shared_router,
            power=power,
        )
        for _ in range(count)
    ]


def build_pipeline(settings: Settings, router: Router | None = None) -> Pipeline:
    return build_pipelines(settings, 1, router)[0]
