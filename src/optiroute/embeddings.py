"""Sentence embeddings."""

from typing import Protocol

import numpy as np
from numpy.typing import NDArray
from sentence_transformers import SentenceTransformer

from optiroute.config import Settings

Vector = NDArray[np.float32]


class Embedder(Protocol):
    def encode(self, texts: list[str]) -> Vector:
        """Return one unit-length row per text."""
        ...


class SentenceEmbedder:
    def __init__(self, settings: Settings) -> None:
        # The CPU keeps embedding work from competing with Ollama for the GPU.
        self._model = SentenceTransformer(
            settings.embedding_model, revision=settings.embedding_revision, device="cpu"
        )

    def encode(self, texts: list[str]) -> Vector:
        vectors = self._model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
        return np.asarray(vectors, dtype=np.float32)


def cosine(embedder: Embedder, first: str, second: str) -> float:
    vectors = embedder.encode([first, second])
    return float(vectors[0] @ vectors[1])
