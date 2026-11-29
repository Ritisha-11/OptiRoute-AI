"""Run every configuration on the held-out test set. Completed configurations are skipped."""

import logging
from dataclasses import asdict, replace
from typing import Any

from codecarbon import OfflineEmissionsTracker

from evaluation import (
    ANSWER_INSTRUCTION,
    RESULTS_DIR,
    Record,
    is_correct,
    load_records,
    provenance,
    write_json,
)
from optiroute.config import Settings, load_settings
from optiroute.llm import LLMUnavailableError
from optiroute.pipeline import Pipeline, PipelineOptions, PipelineResult, build_pipeline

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
ATTEMPTS = 3
logger = logging.getLogger(__name__)


def run_with_retries(
    pipeline: Pipeline, record: Record, options: PipelineOptions
) -> PipelineResult:
    for attempt in range(1, ATTEMPTS):
        try:
            return pipeline.run(record.prompt, options, ANSWER_INSTRUCTION)
        except LLMUnavailableError:
            logger.exception("attempt %d failed on %s", attempt, record.id)
    return pipeline.run(record.prompt, options, ANSWER_INSTRUCTION)


def run_config(
    name: str, options: PipelineOptions, records: list[Record], settings: Settings
) -> dict[str, Any]:
    pipeline = build_pipeline(settings)
    # Load both models first so that start-up time does not count against one configuration.
    for tier in ("small", "large"):
        pipeline.run("Say hello.", replace(ALL_OFF, default_tier=tier))
    tracker = OfflineEmissionsTracker(
        country_iso_code="IND", log_level="error", output_methods=[], measure_power_secs=5
    )
    rows = []
    tracker.start()
    try:
        for record in records:
            result = run_with_retries(pipeline, record, options)
            row = {"id": record.id, "correct": is_correct(record, result.answer)}
            rows.append(row | asdict(result))
            print(name, record.id, result.source, row["correct"], flush=True)
    finally:
        tracker.stop()
    measured = tracker.final_emissions_data
    return {
        "config": name,
        "options": asdict(options),
        "codecarbon": {
            "energy_wh": measured.energy_consumed * 1000,
            "gpu_power_w": measured.gpu_power,
            "duration_s": measured.duration,
        },
        "provenance": provenance(settings),
        "rows": rows,
    }


def main() -> None:
    logging.basicConfig(level=logging.WARNING)
    settings = load_settings()
    records = load_records("test")
    for name, options in CONFIGS.items():
        path = RESULTS_DIR / "test" / f"{name}.json"
        if path.exists():
            print("already complete:", name)
            continue
        write_json(path, run_config(name, options, records, settings))


if __name__ == "__main__":
    main()
