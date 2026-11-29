"""Extraction of the details that change what a question means."""

import re
from collections import Counter
from dataclasses import dataclass

_NUMBER_WORDS = {
    word: str(value)
    for value, word in enumerate(
        [
            "zero",
            "one",
            "two",
            "three",
            "four",
            "five",
            "six",
            "seven",
            "eight",
            "nine",
            "ten",
            "eleven",
            "twelve",
            "thirteen",
            "fourteen",
            "fifteen",
            "sixteen",
            "seventeen",
            "eighteen",
            "nineteen",
            "twenty",
        ]
    )
}
_NEGATIONS = frozenset({"not", "no", "never", "none", "without", "cannot", "except", "neither"})
_DIRECTIONS = frozenset(
    [
        "largest",
        "smallest",
        "biggest",
        "highest",
        "lowest",
        "longest",
        "shortest",
        "oldest",
        "youngest",
        "fastest",
        "slowest",
        "first",
        "last",
        "most",
        "least",
        "more",
        "less",
        "fewer",
        "greater",
        "smaller",
        "larger",
        "before",
        "after",
        "above",
        "below",
        "north",
        "south",
        "east",
        "west",
        "northern",
        "southern",
        "eastern",
        "western",
        "left",
        "right",
        "increase",
        "decrease",
        "increases",
        "decreases",
        "maximum",
        "minimum",
        "max",
        "min",
        "inside",
        "outside",
        "up",
        "down",
        "true",
        "false",
        "heaviest",
        "lightest",
        "hottest",
        "coldest",
        "earliest",
        "latest",
        "nearest",
        "farthest",
        "cheapest",
    ]
)
_NUMBER = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?")
_WORD = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)?")
_MID_SENTENCE_NAME = re.compile(r"(?<=[a-z,;] )[A-Z][A-Za-z]+")


@dataclass(frozen=True)
class KeyFacts:
    """Details two questions must share to have the same answer."""

    numbers: frozenset[str]
    negations: int
    directions: frozenset[str]
    names: frozenset[str]


def words(text: str) -> list[str]:
    return [word.lower().replace("’", "'") for word in _WORD.findall(text)]


def number_counts(text: str) -> Counter[str]:
    digits = [match.replace(",", "") for match in _NUMBER.findall(text)]
    spelled = [_NUMBER_WORDS[word] for word in words(text) if word in _NUMBER_WORDS]
    return Counter(digits + spelled)


def negation_count(text: str) -> int:
    return sum(word in _NEGATIONS or word.endswith("n't") for word in words(text))


def key_facts(text: str) -> KeyFacts:
    return KeyFacts(
        numbers=frozenset(number_counts(text)),
        negations=negation_count(text),
        directions=frozenset(words(text)) & _DIRECTIONS,
        names=frozenset(name.lower() for name in _MID_SENTENCE_NAME.findall(text)),
    )
