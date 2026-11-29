"""Semantic cache: vector search finds similar questions, then a checker confirms the match."""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from optiroute.embeddings import Embedder, Vector

MatchCheck = Callable[[str, str], bool]


@dataclass(frozen=True)
class CacheLookup:
    hit: bool
    similarity: float | None
    matched_prompt: str | None
    answer: str | None
    checks: int


class SemanticCache:
    """Exact cosine search in NumPy: FAISS and torch each load OpenMP, which aborts on macOS."""

    def __init__(self, embedder: Embedder, threshold: float, candidates: int = 2) -> None:
        self._embedder = embedder
        self._threshold = threshold
        self._candidates = candidates
        self._entries: list[tuple[str, str]] = []
        self._vectors: list[Vector] = []

    def __len__(self) -> int:
        return len(self._entries)

    def lookup(self, prompt: str, same_question: MatchCheck) -> CacheLookup:
        """Return the closest stored answer that the checker accepts."""
        if not self._entries:
            return CacheLookup(False, None, None, None, 0)
        scores = np.stack(self._vectors) @ self._embed(prompt)
        nearest = np.argsort(-scores, kind="stable")[: self._candidates]
        checks = 0
        for position in nearest:
            if scores[position] < self._threshold:
                break
            stored, answer = self._entries[position]
            if stored != prompt:
                checks += 1
                if not same_question(stored, prompt):
                    continue
            return CacheLookup(True, float(scores[position]), stored, answer, checks)
        return CacheLookup(False, float(scores[nearest[0]]), None, None, checks)

    def store(self, prompt: str, answer: str) -> None:
        self._vectors.append(self._embed(prompt))
        self._entries.append((prompt, answer))

    def clear(self) -> int:
        cleared = len(self._entries)
        self._entries.clear()
        self._vectors.clear()
        return cleared

    def _embed(self, prompt: str) -> Vector:
        return np.asarray(self._embedder.encode([prompt])[0], dtype=np.float32)
