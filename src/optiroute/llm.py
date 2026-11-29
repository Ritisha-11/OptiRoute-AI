"""Client for local models served by Ollama."""

import time
from dataclasses import dataclass
from typing import Protocol

import httpx

from optiroute.config import Settings


class LLMUnavailableError(RuntimeError):
    """Ollama cannot be reached or cannot run the requested model."""


@dataclass(frozen=True)
class Generation:
    text: str
    input_tokens: int
    output_tokens: int
    seconds: float
    truncated: bool


class LLMClient(Protocol):
    def generate(self, model: str, prompt: str, system: str) -> Generation: ...

    def available_models(self) -> set[str]: ...


class OllamaClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._http = httpx.Client(base_url=settings.ollama_url, timeout=settings.request_timeout_s)

    def generate(self, model: str, prompt: str, system: str) -> Generation:
        messages = [{"role": "user", "content": prompt}]
        if system:
            messages.insert(0, {"role": "system", "content": system})
        body = {
            "model": model,
            "messages": messages,
            "stream": False,
            "think": False,
            "keep_alive": "30m",
            "options": {
                "temperature": 0,
                "seed": self._settings.seed,
                "num_predict": self._settings.max_output_tokens,
                "num_ctx": self._settings.context_tokens,
            },
        }
        start = time.perf_counter()
        try:
            response = self._http.post("/api/chat", json=body)
            response.raise_for_status()
        except httpx.HTTPError as error:
            raise LLMUnavailableError(f"Ollama could not run {model}: {error}") from error
        data = response.json()
        return Generation(
            text=data["message"]["content"].strip(),
            input_tokens=data.get("prompt_eval_count", 0),
            output_tokens=data.get("eval_count", 0),
            seconds=time.perf_counter() - start,
            truncated=data.get("done_reason") == "length",
        )

    def available_models(self) -> set[str]:
        try:
            response = self._http.get("/api/tags", timeout=5.0)
            response.raise_for_status()
        except httpx.HTTPError as error:
            raise LLMUnavailableError(f"Ollama is unreachable: {error}") from error
        return {model["name"] for model in response.json()["models"]}
