"""Semantic cache: FAISS finds similar questions, then a checker confirms the match."""

from collections.abc import Callable
from dataclasses import dataclass

import faiss

from optiroute.embeddings import Embedder, Vector

# torch and faiss each bundle OpenMP on macOS; one faiss thread avoids the clash.
faiss.omp_set_num_threads(1)

MatchCheck = Callable[[str, str], bool]


@dataclass(frozen=True)
class CacheLookup:
    hit: bool
    similarity: float | None
    matched_prompt: str | None
    answer: str | None
    checks: int


class SemanticCache:
    def __init__(self, embedder: Embedder, threshold: float, candidates: int = 2) -> None:
        self._embedder = embedder
        self._threshold = threshold
        self._candidates = candidates
        self._entries: list[tuple[str, str]] = []
        self._index: faiss.IndexFlatIP | None = None

    def __len__(self) -> int:
        return len(self._entries)

    def lookup(self, prompt: str, same_question: MatchCheck) -> CacheLookup:
        """Return the closest stored answer that the checker accepts."""
        if self._index is None:
            return CacheLookup(False, None, None, None, 0)
        count = min(self._candidates, len(self._entries))
        scores, positions = self._index.search(self._embed(prompt), count)
        checks = 0
        for score, position in zip(scores[0], positions[0], strict=True):
            if score < self._threshold:
                break
            stored, answer = self._entries[int(position)]
            if stored != prompt:
                checks += 1
                if not same_question(stored, prompt):
                    continue
            return CacheLookup(True, float(score), stored, answer, checks)
        return CacheLookup(False, float(scores[0][0]), None, None, checks)

    def store(self, prompt: str, answer: str) -> None:
        vector = self._embed(prompt)
        if self._index is None:
            self._index = faiss.IndexFlatIP(vector.shape[1])
        self._index.add(vector)
        self._entries.append((prompt, answer))

    def clear(self) -> int:
        cleared = len(self._entries)
        self._entries.clear()
        self._index = None
        return cleared

    def _embed(self, prompt: str) -> Vector:
        return self._embedder.encode([prompt])
