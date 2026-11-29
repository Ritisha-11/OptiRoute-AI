"""Replay a question stream through the semantic cache without calling a model."""

from dataclasses import dataclass

from evaluation import Record
from optiroute.cache import SemanticCache
from optiroute.embeddings import Embedder


@dataclass(frozen=True)
class CacheReplay:
    threshold: float
    check_facts: bool
    correct_hits: int
    wrong_hits: int
    paraphrases: int


def replay_cache(
    records: list[Record],
    texts: list[str],
    embedder: Embedder,
    threshold: float,
    check_facts: bool,
) -> CacheReplay:
    """Count hits that return the same question's answer, and hits that return another's."""
    cache = SemanticCache(embedder, threshold, check_facts=check_facts)
    correct = wrong = 0
    for record, text in zip(records, texts, strict=True):
        question = record.ref if record.kind == "paraphrase" and record.ref else record.id
        lookup = cache.lookup(text)
        if lookup.answer is None:
            cache.store(text, question)
        elif lookup.answer == question:
            correct += 1
        else:
            wrong += 1
    paraphrases = sum(record.kind == "paraphrase" for record in records)
    return CacheReplay(threshold, check_facts, correct, wrong, paraphrases)
