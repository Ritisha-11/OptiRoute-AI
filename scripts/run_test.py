"""Run every system on the held-out test set in rotating blocks. Safe to stop and restart."""

import argparse
import json
import logging
import time
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any, Literal

from evaluation import (
    ANSWER_INSTRUCTION,
    RESULTS_DIR,
    Record,
    is_correct,
    load_records,
    provenance,
    write_json,
)
from optiroute.config import load_settings
from optiroute.llm import LLMUnavailableError
from optiroute.pipeline import Pipeline, PipelineOptions, PipelineResult, build_pipelines

ALL_OFF = PipelineOptions(False, False, False, False, False)
FULL = PipelineOptions()
CONFIGS: dict[str, PipelineOptions] = {
    "large_plain": ALL_OFF,
    "large_direct": replace(ALL_OFF, fixed_strategy="direct"),
    "small_direct": replace(ALL_OFF, default_tier="small", fixed_strategy="direct"),
    "full": FULL,
    "no_optimize": replace(FULL, optimize=False),
    "no_cache": replace(FULL, cache=False),
    "no_route": replace(FULL, route=False),
    "no_strategy": replace(FULL, strategy=False),
    "no_validate": replace(FULL, validate=False),
}
# Consecutive calls use different questions, so Ollama cannot reuse the previous question's work.
BLOCK_SIZE = 10
ATTEMPTS = 3
WARM_UP_SECONDS = 300
logger = logging.getLogger(__name__)


def schedule(record_count: int) -> list[tuple[str, int]]:
    """Return (system, question position) pairs, rotating the system order in each block."""
    names = list(CONFIGS)
    order = []
    for block, start in enumerate(range(0, record_count, BLOCK_SIZE)):
        shift = block % len(names)
        for name in names[shift:] + names[:shift]:
            stop = min(start + BLOCK_SIZE, record_count)
            order += [(name, position) for position in range(start, stop)]
    return order


def run_with_retries(
    pipeline: Pipeline, record: Record, options: PipelineOptions
) -> PipelineResult:
    for attempt in range(1, ATTEMPTS):
        try:
            return pipeline.run(record.prompt, options, ANSWER_INSTRUCTION)
        except LLMUnavailableError:
            logger.exception("attempt %d failed on %s", attempt, record.id)
    return pipeline.run(record.prompt, options, ANSWER_INSTRUCTION)


def restore(path: Path, pipelines: dict[str, Pipeline]) -> set[tuple[str, str]]:
    """Refill each cache from saved rows and return the finished (system, question) pairs."""
    done = set()
    for line in path.read_text().splitlines() if path.exists() else []:
        row: dict[str, Any] = json.loads(line)
        done.add((row["config"], row["id"]))
        if row["stored"]:
            pipelines[row["config"]].cache.store(row["optimization"]["optimized"], row["answer"])
    return done


def warm_up(pipeline: Pipeline, seconds: float) -> None:
    """Load both models and heat the laptop so that the first block is not faster."""
    prompts = [record.prompt for record in load_records("dev")]
    start = time.monotonic()
    number = 0
    while number < 2 or time.monotonic() - start < seconds:
        options = replace(ALL_OFF, default_tier="large" if number % 2 else "small")
        pipeline.run(prompts[number % len(prompts)], options)
        number += 1


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dev-check", type=int, help="run the first N dev questions instead")
    parser.add_argument("--warm-up", type=float, default=WARM_UP_SECONDS)
    arguments = parser.parse_args()
    logging.basicConfig(level=logging.WARNING)
    settings = load_settings()
    split: Literal["dev", "test"] = "dev" if arguments.dev_check else "test"
    records = load_records(split)[: arguments.dev_check]
    output_dir = RESULTS_DIR / ("dev/rehearsal" if arguments.dev_check else "test")
    output = output_dir / "runs.jsonl"
    output_dir.mkdir(parents=True, exist_ok=True)
    pipelines = dict(zip(CONFIGS, build_pipelines(settings, len(CONFIGS)), strict=True))
    done = restore(output, pipelines)
    write_json(output_dir / f"session_{int(time.time())}.json", provenance(settings))
    warm_up(pipelines["large_plain"], arguments.warm_up)
    for name, position in schedule(len(records)):
        record = records[position]
        if (name, record.id) in done:
            continue
        result = run_with_retries(pipelines[name], record, CONFIGS[name])
        row = {"config": name, "id": record.id, "correct": is_correct(record, result.answer)}
        with output.open("a") as file:
            file.write(json.dumps(row | asdict(result)) + "\n")
        print(name, record.id, result.source, flush=True)


if __name__ == "__main__":
    main()
