import pytest

from conftest import count_words
from optiroute.embeddings import Embedder
from optiroute.optimizer import PromptOptimizer, shorten


def test_removes_filler_greetings_and_repeated_sentences() -> None:
    prompt = (
        "Hello there! Could you please explain how tides work? "
        "I need this for class. I need this for class. Thank you so much in advance!"
    )
    assert shorten(prompt) == "Explain how tides work? I need this for class."


def test_code_and_quoted_text_are_unchanged() -> None:
    prompt = 'Please translate "Could you please   help me?" and fix:\n```\nx  =  1  # please\n```'
    result = shorten(prompt)
    assert '"Could you please   help me?"' in result
    assert "```\nx  =  1  # please\n```" in result


@pytest.mark.parametrize(
    "prompt",
    [
        "Tom is taller than Sam today. Sam is taller than Tom today. Which claim came first?",
        "The shop sold 5 red pens. The shop sold 6 red pens. How many pens in total?",
        'She then said "yes" to him. She then said "no" to him. What changed?',
        "Pick one.\nA) red\nB) blue\nC) green\nD) black",
    ],
)
def test_keeps_sentences_that_differ_in_order_numbers_quotes_or_options(prompt: str) -> None:
    assert shorten(prompt) == prompt


def test_keeps_thanks_that_carry_information() -> None:
    prompt = "Thanks to a 10 percent discount, the bag cost 90. What was the full price?"
    assert shorten(prompt) == prompt


def test_rejects_rewrite_below_similarity_limit(embedder: Embedder) -> None:
    optimizer = PromptOptimizer(embedder, count_words, min_similarity=1.1)
    result = optimizer.optimize("Please could you please name a river?")
    assert not result.applied
    assert result.optimized == result.original
    assert "similarity" in result.reason


def test_prompt_made_only_of_pleasantries_is_kept(embedder: Embedder) -> None:
    result = PromptOptimizer(embedder, count_words, 0.0).optimize("Thank you so much!")
    assert result.optimized == "Thank you so much!"
    assert not result.applied


@pytest.mark.parametrize("prompt", ["", "   ", "\x00", "?", "\x000\x00"])
def test_degenerate_prompts_do_not_crash(embedder: Embedder, prompt: str) -> None:
    PromptOptimizer(embedder, count_words, 0.5).optimize(prompt)
