"""Replay a question stream through the semantic cache without generating answers."""

from dataclasses import dataclass

from evaluation import Record
from optiroute.cache import MatchCheck, SemanticCache
from optiroute.embeddings import Embedder


@dataclass(frozen=True)
class CacheReplay:
    threshold: float
    correct_hits: int
    wrong_hits: int
    checks: int
    paraphrases: int


def replay_cache(
    records: list[Record],
    texts: list[str],
    embedder: Embedder,
    threshold: float,
    candidates: int,
    same_question: MatchCheck,
) -> CacheReplay:
    """Count hits that return the same question's answer, and hits that return another's."""
    cache = SemanticCache(embedder, threshold, candidates)
    correct = wrong = checks = 0
    for record, text in zip(records, texts, strict=True):
        question = record.ref if record.kind == "paraphrase" and record.ref else record.id
        lookup = cache.lookup(text, same_question)
        checks += lookup.checks
        if lookup.answer is None:
            cache.store(text, question)
        elif lookup.answer == question:
            correct += 1
        else:
            wrong += 1
    paraphrases = sum(record.kind == "paraphrase" for record in records)
    return CacheReplay(threshold, correct, wrong, checks, paraphrases)
