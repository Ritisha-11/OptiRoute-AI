from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from conftest import FakeLLM
from optiroute.api import create_app
from optiroute.config import Settings
from optiroute.pipeline import Pipeline


@pytest.fixture
def client(pipeline: Pipeline, llm: FakeLLM) -> Iterator[TestClient]:
    with TestClient(create_app(Settings(), lambda _: pipeline, llm)) as test_client:
        yield test_client


def test_query_response_matches_the_documented_contract(client: TestClient) -> None:
    body = client.post("/api/query", json={"prompt": "Name a long river"}).json()
    assert set(body) == {
        "answer", "source", "model", "optimization", "cache",
        "routing", "strategy", "validation", "metrics",
    }  # fmt: skip
    assert set(body["cache"]) == {"hit", "similarity", "matched_prompt", "checks"}
    assert set(body["validation"]) == {"passed", "issues", "escalated"}
    assert set(body["metrics"]) == {
        "input_tokens", "output_tokens", "model_calls",
        "latency_ms", "overhead_ms", "energy_wh", "energy_is_estimate",
    }  # fmt: skip


def test_validate_option_is_read_from_its_json_name(client: TestClient) -> None:
    request = {"prompt": "Name a river", "options": {"validate": False}}
    assert client.post("/api/query", json=request).json()["validation"] is None


def test_totals_and_cache_clear(client: TestClient) -> None:
    for _ in range(2):
        client.post("/api/query", json={"prompt": "Name a long river"})
    totals = client.get("/api/metrics").json()
    assert (totals["queries"], totals["cache_hits"], totals["model_calls"]) == (2, 1, 1)
    assert client.post("/api/cache/clear").json() == {"cleared": 1}


@pytest.mark.parametrize("prompt", ["", "   ", "x" * 8001])
def test_invalid_prompts_are_rejected(client: TestClient, prompt: str) -> None:
    response = client.post("/api/query", json={"prompt": prompt})
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], str)


def test_ollama_failure_is_reported(client: TestClient, llm: FakeLLM) -> None:
    llm.available = False
    assert client.post("/api/query", json={"prompt": "Name a river"}).status_code == 503
    assert client.get("/api/health").json()["status"] == "degraded"
