"""Cheap checks that catch unusable answers. They cannot detect confident mistakes."""

import re
from collections import Counter
from dataclasses import dataclass

from optiroute.llm import Generation

_UNCERTAIN = re.compile(
    r"\b(?:i(?:'m| am) (?:not sure|unsure|unable to)|i (?:don't|do not) know|"
    r"i (?:can't|cannot) (?:answer|determine|help)|"
    r"(?:not enough|insufficient) information)\b",
    re.IGNORECASE,
)
_MAX_LINE_REPEATS = 4


@dataclass(frozen=True)
class ValidationResult:
    passed: bool
    issues: list[str]


def validate(generation: Generation) -> ValidationResult:
    issues: list[str] = []
    text = generation.text.replace("’", "'").strip()
    if not text:
        issues.append("empty answer")
    if generation.truncated:
        issues.append("answer was cut off at the token limit")
    if _UNCERTAIN.search(text):
        issues.append("the model said it was unsure")
    lines = Counter(line.strip() for line in text.splitlines() if line.strip())
    if lines and max(lines.values()) >= _MAX_LINE_REPEATS:
        issues.append("the answer repeats itself")
    return ValidationResult(not issues, issues)
