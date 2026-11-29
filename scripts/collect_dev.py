"""Run both models on the development set. Safe to stop and restart."""

import argparse
import json
from dataclasses import replace

from evaluation import (
    ANSWER_INSTRUCTION,
    RESULTS_DIR,
    is_correct,
    load_records,
    provenance,
    write_json,
)
from optiroute.config import Settings
from optiroute.pipeline import PipelineOptions, build_pipeline
from optiroute.router import RoutingDecision

OUTPUT = RESULTS_DIR / "dev" / "model_runs.jsonl"


class UnusedRouter:
    def route(self, prompt: str) -> RoutingDecision:
        raise RuntimeError("routing must stay off while collecting development data")


_OPTIMIZE_ONLY = PipelineOptions(cache=False, route=False, strategy=False, validate=False)
CONFIGS = {
    "small_direct": replace(_OPTIMIZE_ONLY, default_tier="small", fixed_strategy="direct"),
    "large_step_by_step": replace(_OPTIMIZE_ONLY, fixed_strategy="step_by_step"),
    "large_plain": replace(_OPTIMIZE_ONLY, optimize=False),
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, help="run only the first N records, without saving")
    limit = parser.parse_args().limit
    settings = Settings()
    records = load_records("dev")[:limit]
    pipeline = build_pipeline(settings, router=UnusedRouter())
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if limit is None and OUTPUT.exists():
        rows = [json.loads(line) for line in OUTPUT.read_text().splitlines()]
        done = {(row["config"], row["id"]) for row in rows}
    if limit is None and not done:
        write_json(OUTPUT.with_name("provenance.json"), provenance(settings))
    for name, options in CONFIGS.items():
        for record in records:
            if (name, record.id) in done:
                continue
            result = pipeline.run(record.prompt, options, ANSWER_INSTRUCTION)
            row = {
                "config": name,
                "id": record.id,
                "text": result.optimization.optimized,
                "correct": is_correct(record, result.answer),
                "answer": result.answer,
                "seconds": result.metrics.small_seconds + result.metrics.large_seconds,
                "output_tokens": result.metrics.output_tokens,
            }
            print(name, record.id, row["correct"], f"{row['seconds']:.1f}s", flush=True)
            if limit is None:
                with OUTPUT.open("a") as file:
                    file.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    main()
