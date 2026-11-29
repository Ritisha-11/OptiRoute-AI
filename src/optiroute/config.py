"""Runtime settings, with values tuned on the development set loaded from disk."""

import json
from dataclasses import dataclass, replace
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TUNED_PATH = PROJECT_ROOT / "config" / "tuned.json"
ROUTER_PATH = PROJECT_ROOT / "config" / "router.joblib"
POWER_PATH = PROJECT_ROOT / "config" / "power_profile.json"


@dataclass(frozen=True)
class Settings:
    small_model: str = "llama3.2:latest"
    large_model: str = "qwen3:8b"
    ollama_url: str = "http://localhost:11434"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_revision: str = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
    tokenizer_model: str = "Qwen/Qwen3-8B"
    tokenizer_revision: str = "b968826d9c46dd6066d109eabc6255188de91218"
    max_output_tokens: int = 768
    context_tokens: int = 4096
    seed: int = 42
    request_timeout_s: float = 180.0
    min_optimization_similarity: float = 0.85
    cache_threshold: float = 0.60
    cache_candidates: int = 2
    router_threshold: float = 0.5


def load_settings(path: Path = TUNED_PATH) -> Settings:
    """Return default settings, overridden by tuned thresholds when they exist."""
    if not path.exists():
        return Settings()
    tuned = json.loads(path.read_text())
    return replace(
        Settings(),
        cache_threshold=float(tuned["cache_threshold"]),
        router_threshold=float(tuned["router_threshold"]),
    )
