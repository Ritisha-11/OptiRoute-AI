"""Rejected idea: drop background sentences that are not similar to the question (dev data)."""

import re

from evaluation import RESULTS_DIR, load_records, provenance, write_json
from optiroute.config import Settings
from optiroute.embeddings import Embedder, SentenceEmbedder
from optiroute.optimizer import shorten
from optiroute.text import key_facts, words
from optiroute.tokens import load_token_counter

CUTOFFS = (0.0, 0.1, 0.2, 0.3, 0.4, 1.1)
EXAMPLE_CUTOFF = 0.3
EXAMPLES = ("dev-013", "dev-041")

_SENTENCE_END = re.compile(r"(?<=[.!?])[ \t]+(?=[A-Z\"“])|(?<=\n)")
_QUOTED = re.compile(r"```|`[^`\n]+`|\"[^\"\n]+\"|“[^”\n]+”")
_NAME = re.compile(r"(?<=[a-z,;] )(?!I\b)[A-Z]\w+")
_LIST_ITEM = re.compile(r"^\s*(?:[-*•]|\(?[A-Za-z0-9]{1,2}[).:])\s")
_LOGIC_WORDS = frozenset(
    {
        "if", "unless", "only", "all", "every", "each", "any", "some", "both", "either",
        "than", "when", "while", "until", "because", "so", "but", "however", "must",
        "should", "can", "same", "except", "instead", "whichever", "whoever", "always",
    }
)  # fmt: skip


def is_background(sentence: str) -> bool:
    facts = key_facts(sentence)
    return not (
        "?" in sentence
        or ":" in sentence
        or _LIST_ITEM.match(sentence)
        or facts.numbers
        or facts.negations
        or facts.directions
        or _NAME.search(sentence)
        or _LOGIC_WORDS & set(words(sentence))
    )


def drop_background(text: str, embedder: Embedder, cutoff: float) -> str:
    """Drop background sentences whose similarity to the question is below the cutoff."""
    sentences = _SENTENCE_END.split(text)
    question = next((item for item in reversed(sentences) if "?" in item), None)
    background = [item for item in sentences if item.strip() and is_background(item)]
    if _QUOTED.search(text) or question is None or not background:
        return text
    vectors = embedder.encode([question, *background])
    relevance = vectors[1:] @ vectors[0]
    dropped = {item for item, score in zip(background, relevance, strict=True) if score < cutoff}
    kept = [item for item in sentences if item not in dropped]
    return "".join(item if item.endswith("\n") else item + " " for item in kept).strip()


def main() -> None:
    settings = Settings()
    embedder, count = SentenceEmbedder(settings), load_token_counter(settings)
    records = load_records("dev")
    shortened = {record.id: shorten(record.prompt) for record in records}
    before = sum(count(record.prompt) for record in records)
    sweep = []
    for cutoff in CUTOFFS:
        texts = [drop_background(text, embedder, cutoff) for text in shortened.values()]
        after = sum(count(text) for text in texts)
        saving = 1 - after / before
        sweep.append({"cutoff": cutoff, "before": before, "after": after, "saving": saving})
    examples = {
        name: {
            "before": shortened[name],
            "after": drop_background(shortened[name], embedder, EXAMPLE_CUTOFF),
        }
        for name in EXAMPLES
    }
    report = {
        "sweep": sweep,
        "example_cutoff": EXAMPLE_CUTOFF,
        "examples": examples,
        "provenance": provenance(settings),
    }
    write_json(RESULTS_DIR / "dev" / "background_experiment.json", report)


if __name__ == "__main__":
    main()
