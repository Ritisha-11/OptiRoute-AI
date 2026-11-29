"""Rule-based prompt shortening that rejects any rewrite that loses key details."""

import re
from dataclasses import dataclass

from optiroute.embeddings import Embedder, cosine
from optiroute.text import key_facts, number_counts, words
from optiroute.tokens import TokenCounter

_PROTECTED = re.compile(r"```.*?```|`[^`\n]+`|\"[^\"\n]+\"|“[^”\n]+”", re.DOTALL)
_SENTENCE_END = re.compile(r"(?<=[.!?])[ \t]+(?=[A-Z\"“\x00])|(?<=\n)")
_MIN_DUPLICATE_WORDS = 4

_FILLER = re.compile(
    r"\b(?:"
    r"(?:could|can|would|will) you (?:please |kindly |possibly )*(?=\w)"
    r"|(?:please|kindly)\b,?"
    r"|i (?:was|am|'m) (?:just )?wondering (?:if|whether) you (?:could|can|would)"
    r"|i would (?:really |greatly )?(?:like|love) (?:for )?you to"
    r"|i(?: would|'d) (?:really |greatly )?appreciate it if you (?:could|would)"
    r"|if (?:it is|it's|that is|that's) (?:not too much trouble|okay|ok|possible)(?: with you)?,?"
    r"|if you don't mind,?"
    r"|(?:basically|actually|honestly|literally),?"
    r")[ \t]*",
    re.IGNORECASE,
)
_SOCIAL_SENTENCE = re.compile(
    r"^(?:"
    r"(?:hi|hello|hey|greetings)(?: there| everyone| again)?"
    r"|(?:good (?:morning|afternoon|evening))"
    r"|(?:thanks|thank you)(?: (?:so|very) much| a lot| a ton)?"
    r"(?: in advance| again| for (?:your|the|any) (?:help|time|patience))?"
    r"|i (?:hope|trust) (?:you(?:'re| are) (?:doing )?well|this makes sense)"
    r"|(?:any help (?:would be|is) (?:greatly |much )?appreciated)"
    r"|sorry (?:for|about) the (?:long|lengthy) (?:message|question|post|text)"
    r")[\s.!,]*$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class OptimizationResult:
    original: str
    optimized: str
    original_tokens: int
    optimized_tokens: int
    similarity: float
    applied: bool
    reason: str


def shorten(prompt: str) -> str:
    """Remove filler, social sentences and repeated sentences outside protected spans."""
    protected: list[str] = []

    def hide(match: re.Match[str]) -> str:
        protected.append(match.group())
        return f"\x00{len(protected) - 1}\x00"

    text = _PROTECTED.sub(hide, prompt.replace("\x00", ""))
    text = _drop_redundant_sentences(text)
    text = _FILLER.sub("", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" ?\n ?", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    text = re.sub(r"\x00(\d+)\x00", lambda match: protected[int(match.group(1))], text)
    return text[:1].upper() + text[1:] if prompt.strip()[:1].isupper() else text


def _drop_redundant_sentences(text: str) -> str:
    seen: set[tuple[str, ...]] = set()
    kept: list[str] = []
    for sentence in _SENTENCE_END.split(text):
        if _SOCIAL_SENTENCE.match(sentence.strip()):
            continue
        # Word order, digits and placeholders stay in the key: "A beats B" is not "B beats A".
        key = tuple(re.findall(r"\x00\d+\x00|[\w'’]+", sentence.lower()))
        if len(key) >= _MIN_DUPLICATE_WORDS and key in seen:
            continue
        seen.add(key)
        kept.append(sentence if sentence.endswith("\n") else sentence + " ")
    return "".join(kept)


class PromptOptimizer:
    def __init__(
        self,
        embedder: Embedder,
        count_tokens: TokenCounter,
        min_similarity: float,
    ) -> None:
        self._embedder = embedder
        self._count_tokens = count_tokens
        self._min_similarity = min_similarity

    def optimize(self, prompt: str) -> OptimizationResult:
        candidate = shorten(prompt)
        original_tokens = self._count_tokens(prompt)
        candidate_tokens = self._count_tokens(candidate)
        if candidate_tokens >= original_tokens:
            return self._keep(prompt, original_tokens, 1.0, "")
        lost = _lost_detail(prompt, candidate)
        similarity = cosine(self._embedder, prompt, candidate)
        if lost:
            return self._keep(prompt, original_tokens, similarity, lost)
        if similarity < self._min_similarity:
            reason = f"similarity {similarity:.2f} is below {self._min_similarity:.2f}"
            return self._keep(prompt, original_tokens, similarity, reason)
        return OptimizationResult(
            prompt, candidate, original_tokens, candidate_tokens, similarity, True, ""
        )

    def unchanged(self, prompt: str) -> OptimizationResult:
        return self._keep(prompt, self._count_tokens(prompt), 1.0, "")

    @staticmethod
    def _keep(prompt: str, tokens: int, similarity: float, reason: str) -> OptimizationResult:
        return OptimizationResult(prompt, prompt, tokens, tokens, similarity, False, reason)


def _lost_detail(original: str, candidate: str) -> str:
    if not words(candidate) and not number_counts(candidate):
        return "the rewrite would be empty"
    before, after = key_facts(original), key_facts(candidate)
    if before.numbers != after.numbers:
        return "the rewrite would lose a number"
    if bool(before.negations) != bool(after.negations):
        return "the rewrite would lose a negation"
    if before.directions != after.directions:
        return "the rewrite would lose a comparison or direction"
    return ""
