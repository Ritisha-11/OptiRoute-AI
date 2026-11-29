import pytest

from conftest import FakeLLM, FixedRouter
from optiroute.energy import PowerProfile
from optiroute.llm import Generation
from optiroute.pipeline import Pipeline, PipelineOptions
from optiroute.validator import validate

SMALL, LARGE = "llama3.2:latest", "qwen3:8b"


def test_repeated_question_makes_no_second_model_call(pipeline: Pipeline, llm: FakeLLM) -> None:
    first = pipeline.run("Please name a long river", PipelineOptions())
    second = pipeline.run("Name a long river", PipelineOptions())
    assert first.source == "small"
    assert second.source == "cache"
    assert second.answer == first.answer
    assert second.metrics.model_calls == 0
    assert len(llm.calls) == 1


def test_cache_check_cost_is_counted_on_hits_and_misses(pipeline: Pipeline, llm: FakeLLM) -> None:
    pipeline.run("Name one very long river", PipelineOptions())
    hit = pipeline.run("Name one very long old river", PipelineOptions())
    assert (hit.source, hit.model, hit.metrics.model_calls) == ("cache", None, 1)
    assert hit.metrics.input_tokens == 20
    llm.questions_match = False
    miss = pipeline.run("Name one very long deep river", PipelineOptions())
    assert (miss.source, miss.metrics.model_calls) == ("small", 2)


def test_rejected_small_answer_escalates_and_counts_both_calls(
    pipeline: Pipeline, llm: FakeLLM
) -> None:
    llm.replies[SMALL] = Generation("I'm not sure.", 10, 4, 0.0, False)
    result = pipeline.run("Name a long river", PipelineOptions())
    assert [call[0] for call in llm.calls] == [SMALL, LARGE]
    assert result.escalated
    assert result.source == "large"
    assert result.strategy == "step_by_step"
    assert result.metrics.output_tokens == 9
    assert result.metrics.model_calls == 2


def test_without_validation_bad_answers_are_not_escalated_or_cached(
    pipeline: Pipeline, llm: FakeLLM
) -> None:
    llm.replies[SMALL] = Generation("The river is", 10, 4, 0.0, truncated=True)
    result = pipeline.run("Name a long river", PipelineOptions(validate=False))
    assert not result.escalated
    assert result.validation is None
    assert len(pipeline.cache) == 0


def test_all_stages_off_sends_the_exact_prompt_to_the_default_model(
    pipeline: Pipeline, llm: FakeLLM
) -> None:
    options = PipelineOptions(False, False, False, False, False)
    result = pipeline.run("Please, please help", options, instruction="End with Answer:")
    assert llm.calls == [(LARGE, "Please, please help", "End with Answer:")]
    assert (result.cache, result.routing, result.validation) == (None, None, None)
    assert len(pipeline.cache) == 0


def test_strategy_follows_difficulty_even_when_routing_is_off(
    pipeline: Pipeline, router: FixedRouter
) -> None:
    router.tier = "small"
    result = pipeline.run("Name a river", PipelineOptions(route=False, cache=False))
    assert (result.source, result.strategy, result.routing) == ("large", "direct", None)


def test_fixed_strategy_is_used_only_when_adaptive_strategy_is_off(
    pipeline: Pipeline, llm: FakeLLM
) -> None:
    options = PipelineOptions(False, False, False, False, False, fixed_strategy="direct")
    assert pipeline.run("Name a river", options).strategy == "direct"
    assert "concisely" in llm.calls[0][2]


@pytest.mark.parametrize(
    ("generation", "passed"),
    [
        (Generation("Paris", 1, 1, 0.1, False), True),
        (Generation("  ", 1, 1, 0.1, False), False),
        (Generation("Paris is", 1, 1, 0.1, True), False),
        (Generation("I don’t know that.", 1, 1, 0.1, False), False),
        (Generation("again\n" * 5, 1, 1, 0.1, False), False),
    ],
)
def test_validator(generation: Generation, passed: bool) -> None:
    assert validate(generation).passed is passed


def test_energy_matches_hand_calculation() -> None:
    profile = PowerProfile(idle_w=10.0, small_w=20.0, large_w=30.0)
    # 9 s at 20 W + 12 s at 30 W + 18 s at 10 W = 720 J = 0.2 Wh
    assert profile.energy_wh({"small": 9.0, "large": 12.0}, 18.0) == pytest.approx(0.2)
