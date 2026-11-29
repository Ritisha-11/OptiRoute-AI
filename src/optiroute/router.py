"""Routing between the small and the large model."""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Protocol

import joblib
import numpy as np
from numpy.typing import NDArray

from optiroute.text import negation_count, number_counts, words

Tier = Literal["small", "large"]

FEATURE_NAMES = (
    "log_words",
    "numbers",
    "conditionals",
    "quantifiers",
    "comparisons",
    "negations",
    "sentences",
    "has_options",
)
_CONDITIONALS = frozenset({"if", "then", "unless", "when", "otherwise", "each", "every", "per"})
_QUANTIFIERS = frozenset(
    {"all", "some", "none", "only", "exactly", "both", "either", "total", "remaining", "left"}
)
_COMPARISONS = frozenset(
    {"more", "less", "fewer", "than", "older", "younger", "taller", "shorter", "before", "after"}
)


@dataclass(frozen=True)
class RoutingDecision:
    tier: Tier
    probability_large: float
    reason: str


class Classifier(Protocol):
    def predict_proba(self, features: NDArray[np.float64]) -> NDArray[np.float64]: ...


class Router(Protocol):
    def route(self, prompt: str) -> RoutingDecision: ...


def prompt_features(prompt: str) -> NDArray[np.float64]:
    tokens = words(prompt)
    return np.array(
        [
            np.log1p(len(tokens)),
            sum(number_counts(prompt).values()),
            sum(token in _CONDITIONALS for token in tokens),
            sum(token in _QUANTIFIERS for token in tokens),
            sum(token in _COMPARISONS for token in tokens),
            negation_count(prompt),
            len(re.findall(r"[.!?](?:\s|$)", prompt)),
            float(bool(re.search(r"\bA[).:]", prompt))),
        ],
        dtype=np.float64,
    )


class LearnedRouter:
    """Uses a classifier trained to predict when the small model answers wrongly."""

    def __init__(self, classifier: Classifier, threshold: float) -> None:
        self._classifier = classifier
        self._threshold = threshold

    @classmethod
    def load(cls, path: Path, threshold: float) -> "LearnedRouter":
        return cls(joblib.load(path), threshold)

    def route(self, prompt: str) -> RoutingDecision:
        features = prompt_features(prompt).reshape(1, -1)
        probability = float(self._classifier.predict_proba(features)[0, 1])
        tier: Tier = "large" if probability >= self._threshold else "small"
        relation = "at or above" if tier == "large" else "below"
        reason = (
            f"estimated chance that the small model fails is {probability:.2f}, "
            f"{relation} the {self._threshold:.2f} threshold"
        )
        return RoutingDecision(tier, probability, reason)
