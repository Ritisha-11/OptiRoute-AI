import zlib
from dataclasses import dataclass, field

import numpy as np
import pytest

from optiroute.cache import SemanticCache
from optiroute.config import Settings
from optiroute.embeddings import Embedder, Vector
from optiroute.energy import PowerProfile
from optiroute.llm import Generation, LLMUnavailableError
from optiroute.optimizer import PromptOptimizer
from optiroute.pipeline import Pipeline
from optiroute.router import RoutingDecision, Tier
from optiroute.text import words


class BagOfWordsEmbedder:
    def encode(self, texts: list[str]) -> Vector:
        vectors = np.zeros((len(texts), 512), dtype=np.float32)
        for row, text in enumerate(texts):
            for word in words(text) or ["empty"]:
                vectors[row, zlib.crc32(word.encode()) % 512] += 1
        return np.asarray(vectors / np.linalg.norm(vectors, axis=1, keepdims=True), np.float32)


@dataclass
class FakeLLM:
    replies: dict[str, Generation] = field(default_factory=dict)
    calls: list[tuple[str, str, str]] = field(default_factory=list)
    available: bool = True
    questions_match: bool = True

    def generate(self, model: str, prompt: str, system: str) -> Generation:
        if not self.available:
            raise LLMUnavailableError("Ollama is unreachable")
        self.calls.append((model, prompt, system))
        if prompt.startswith("Question 1:"):
            return Generation("SAME" if self.questions_match else "DIFFERENT", 20, 1, 0.0, False)
        return self.replies.get(model, Generation(f"answer from {model}", 10, 5, 0.0, False))

    def available_models(self) -> set[str]:
        if not self.available:
            raise LLMUnavailableError("Ollama is unreachable")
        return {"llama3.2:latest", "qwen3:8b"}


@dataclass
class FixedRouter:
    tier: Tier = "small"

    def route(self, prompt: str) -> RoutingDecision:
        return RoutingDecision(self.tier, 0.2 if self.tier == "small" else 0.8, "fixed")


def count_words(text: str) -> int:
    return len(text.split())


@pytest.fixture
def embedder() -> Embedder:
    return BagOfWordsEmbedder()


@pytest.fixture
def llm() -> FakeLLM:
    return FakeLLM()


@pytest.fixture
def router() -> FixedRouter:
    return FixedRouter()


@pytest.fixture
def pipeline(embedder: Embedder, llm: FakeLLM, router: FixedRouter) -> Pipeline:
    return Pipeline(
        settings=Settings(),
        llm=llm,
        optimizer=PromptOptimizer(embedder, count_words, 0.5),
        cache=SemanticCache(embedder, threshold=0.8),
        router=router,
        power=PowerProfile(idle_w=10.0, small_w=20.0, large_w=30.0),
    )
