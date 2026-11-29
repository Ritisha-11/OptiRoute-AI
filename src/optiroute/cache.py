"""Semantic cache: FAISS similarity search plus a check on key details."""

from dataclasses import dataclass

import faiss

from optiroute.embeddings import Embedder, Vector
from optiroute.text import KeyFacts, key_facts

# torch and faiss each bundle OpenMP on macOS; one faiss thread avoids the clash.
faiss.omp_set_num_threads(1)


@dataclass(frozen=True)
class CacheLookup:
    hit: bool
    similarity: float | None
    matched_prompt: str | None
    answer: str | None


@dataclass(frozen=True)
class _Entry:
    prompt: str
    answer: str
    facts: KeyFacts


class SemanticCache:
    def __init__(
        self, embedder: Embedder, threshold: float, candidates: int = 5, check_facts: bool = True
    ) -> None:
        self._embedder = embedder
        self._threshold = threshold
        self._candidates = candidates
        self._check_facts = check_facts
        self._entries: list[_Entry] = []
        self._index: faiss.IndexFlatIP | None = None

    def __len__(self) -> int:
        return len(self._entries)

    def lookup(self, prompt: str) -> CacheLookup:
        if self._index is None:
            return CacheLookup(False, None, None, None)
        count = min(self._candidates, len(self._entries))
        scores, positions = self._index.search(self._embed(prompt), count)
        facts = key_facts(prompt)
        for score, position in zip(scores[0], positions[0], strict=True):
            if score < self._threshold:
                break
            entry = self._entries[int(position)]
            if not self._check_facts or entry.facts == facts:
                return CacheLookup(True, float(score), entry.prompt, entry.answer)
        return CacheLookup(False, float(scores[0][0]), None, None)

    def store(self, prompt: str, answer: str) -> None:
        vector = self._embed(prompt)
        if self._index is None:
            self._index = faiss.IndexFlatIP(vector.shape[1])
        self._index.add(vector)
        self._entries.append(_Entry(prompt, answer, key_facts(prompt)))

    def clear(self) -> int:
        cleared = len(self._entries)
        self._entries.clear()
        self._index = None
        return cleared

    def _embed(self, prompt: str) -> Vector:
        return self._embedder.encode([prompt])
