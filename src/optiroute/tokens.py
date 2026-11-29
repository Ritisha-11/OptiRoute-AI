"""Token counting."""

from collections.abc import Callable

from tokenizers import Tokenizer

from optiroute.config import Settings

TokenCounter = Callable[[str], int]


def load_token_counter(settings: Settings) -> TokenCounter:
    tokenizer = Tokenizer.from_pretrained(
        settings.tokenizer_model, revision=settings.tokenizer_revision
    )

    def count(text: str) -> int:
        return len(tokenizer.encode(text).ids)

    return count
