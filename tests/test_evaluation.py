from typing import Literal

import pytest

from evaluation import Record, is_correct


def _record(
    answer_type: Literal["number", "choice", "text"], answer: float | str | list[str]
) -> Record:
    return Record("x", "base", None, "concise", "factual", "?", answer_type, answer)


@pytest.mark.parametrize(
    ("reply", "correct"),
    [
        ("3 + 4 = 7\nAnswer: 7", True),
        ("**Answer: $1,250.00**", False),
        ("Answer: 8\nWait, I made a slip.\nAnswer: 7", True),
        ("It is 7.0", True),
        ("Answer: 14/2", True),
        ("Answer: 70", False),
        ("Answer: -7", False),
        ("Answer: unknown", False),
        ("", False),
    ],
)
def test_number_grading(reply: str, correct: bool) -> None:
    assert is_correct(_record("number", 7), reply) is correct


def test_number_grading_handles_thousands_and_currency() -> None:
    assert is_correct(_record("number", 1250), "**Answer: $1,250.00**")


def test_text_grading_matches_equivalent_accents() -> None:
    assert is_correct(_record("text", ["caf\u00e9"]), "Answer: Cafe\u0301")


@pytest.mark.parametrize(
    ("reply", "correct"),
    [("Answer: B", True), ("Answer: (b) Paris", True), ("Answer: A, not B", False),
     ("Answer: Because", False)],
)  # fmt: skip
def test_choice_grading(reply: str, correct: bool) -> None:
    assert is_correct(_record("choice", "B"), reply) is correct


@pytest.mark.parametrize(
    ("reply", "correct"),
    [("Answer: The Nile.", True), ("The Nile is long.\nAnswer: Amazon", False),
     ("Answer: juvenile", False)],
)  # fmt: skip
def test_text_grading(reply: str, correct: bool) -> None:
    assert is_correct(_record("text", ["nile"]), reply) is correct
