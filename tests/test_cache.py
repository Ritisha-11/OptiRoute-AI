from optiroute.cache import SemanticCache
from optiroute.embeddings import Embedder


def accept(stored: str, asked: str) -> bool:
    return True


def reject(stored: str, asked: str) -> bool:
    return False


def test_checker_decides_whether_a_similar_question_is_a_hit(embedder: Embedder) -> None:
    cache = SemanticCache(embedder, threshold=0.6)
    cache.store("How far does a car go in 3 hours", "180 km")
    asked = "How far does a car go in 4 hours"
    accepted, rejected = cache.lookup(asked, accept), cache.lookup(asked, reject)
    assert (accepted.hit, accepted.answer, accepted.checks) == (True, "180 km", 1)
    assert (rejected.hit, rejected.answer, rejected.checks) == (False, None, 1)


def test_identical_prompt_needs_no_check(embedder: Embedder) -> None:
    cache = SemanticCache(embedder, threshold=0.6)
    cache.store("Name a river", "Nile")
    lookup = cache.lookup("Name a river", reject)
    assert (lookup.hit, lookup.checks) == (True, 0)


def test_dissimilar_question_is_not_checked(embedder: Embedder) -> None:
    cache = SemanticCache(embedder, threshold=0.6)
    cache.store("Name a long river", "Nile")
    lookup = cache.lookup("How do volcanoes form", accept)
    assert (lookup.hit, lookup.checks) == (False, 0)


def test_second_candidate_is_tried_when_the_first_is_rejected(embedder: Embedder) -> None:
    cache = SemanticCache(embedder, threshold=0.5)
    cache.store("add some red apples to the box", "seven")
    cache.store("now add some red apples to the big box", "nine")
    asked = "now add some red apples to the box"
    tried: list[str] = []

    def accept_second(stored: str, _: str) -> bool:
        tried.append(stored)
        return len(tried) == 2

    lookup = cache.lookup(asked, accept_second)
    assert (lookup.hit, lookup.checks) == (True, 2)
    assert lookup.matched_prompt == tried[1]


def test_clear_empties_the_cache(embedder: Embedder) -> None:
    cache = SemanticCache(embedder, threshold=0.5)
    cache.store("name a river", "Nile")
    assert cache.clear() == 1
    assert len(cache) == 0
    assert cache.lookup("name a river", accept).similarity is None
