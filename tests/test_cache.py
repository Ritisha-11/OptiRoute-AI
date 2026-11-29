import pytest

from optiroute.cache import SemanticCache
from optiroute.embeddings import Embedder


def test_returns_answer_for_reworded_question(embedder: Embedder) -> None:
    cache = SemanticCache(embedder, threshold=0.7)
    cache.store("what is the capital city of France", "Paris")
    lookup = cache.lookup("what is the capital of France")
    assert lookup.hit
    assert lookup.answer == "Paris"


@pytest.mark.parametrize(
    ("stored", "asked"),
    [
        ("How far does a car go in 3 hours", "How far does a car go in 4 hours"),
        ("How far does a car go in three hours", "How far does a car go in four hours"),
        ("Which planet is the largest of all", "Which planet is the smallest of all"),
        ("Which of these animals can fly", "Which of these animals can not fly"),
        ("What is the capital of France", "What is the capital of Spain"),
    ],
)
def test_key_detail_check_blocks_near_misses(embedder: Embedder, stored: str, asked: str) -> None:
    unchecked = SemanticCache(embedder, threshold=0.6, check_facts=False)
    checked = SemanticCache(embedder, threshold=0.6)
    for cache in (unchecked, checked):
        cache.store(stored, "stored answer")
    assert unchecked.lookup(asked).hit
    assert not checked.lookup(asked).hit


def test_lower_ranked_match_is_used_when_the_best_one_fails_the_check(embedder: Embedder) -> None:
    cache = SemanticCache(embedder, threshold=0.5)
    cache.store("add 3 and then add 4 apples to the box", "seven")
    cache.store("now add 5 and then add 4 apples to the box", "nine")
    assert cache.lookup("now add 3 and then add 4 apples to the box").answer == "seven"


def test_clear_empties_the_cache(embedder: Embedder) -> None:
    cache = SemanticCache(embedder, threshold=0.5)
    cache.store("name a river", "Nile")
    assert cache.clear() == 1
    assert len(cache) == 0
    assert cache.lookup("name a river").similarity is None
