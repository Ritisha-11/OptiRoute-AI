"""Turn the saved test runs into summary numbers and Markdown tables."""

import json
from statistics import mean
from typing import Any

import numpy as np
from numpy.typing import NDArray

from evaluation import RESULTS_DIR, load_records, write_json
from run_test import CONFIGS

BASELINES = ("large_plain", "large_direct")
RESAMPLES = 10_000
QUALITY_MARGIN = 0.10


def load_rows(name: str) -> list[dict[str, Any]]:
    """Return one row per test question, in dataset order."""
    lines = (RESULTS_DIR / "test" / "runs.jsonl").read_text().splitlines()
    rows = [row for row in map(json.loads, lines) if row["config"] == name]
    by_id = {row["id"]: row for row in rows}
    expected = [record.id for record in load_records("test")]
    if len(rows) != len(expected) or set(by_id) != set(expected):
        raise ValueError(f"{name} does not have exactly one row per test question")
    return [by_id[record_id] for record_id in expected]


def describe(name: str) -> dict[str, Any]:
    rows = load_rows(name)
    records = {record.id: record for record in load_records("test")}
    metrics = [row["metrics"] for row in rows]
    hits = [row for row in rows if row["source"] == "cache"]
    original = sum(row["optimization"]["original_tokens"] for row in rows)
    optimized = sum(row["optimization"]["optimized_tokens"] for row in rows)
    return {
        "queries": len(rows),
        "accuracy": mean(row["correct"] for row in rows),
        "input_tokens": sum(m["input_tokens"] for m in metrics),
        "output_tokens": sum(m["output_tokens"] for m in metrics),
        "model_calls": sum(m["model_calls"] for m in metrics),
        "large_answers": sum(row["source"] == "large" for row in rows),
        "escalations": sum(row["escalated"] for row in rows),
        "cache_checks": sum(row["cache"]["checks"] for row in rows if row["cache"]),
        "cache_hits": len(hits),
        "cache_hits_on_paraphrases": sum(records[row["id"]].kind == "paraphrase" for row in hits),
        "wrong_cache_answers": sum(not row["correct"] for row in hits),
        "prompt_token_reduction": 1 - optimized / original,
        "rewrites_applied": sum(row["optimization"]["applied"] for row in rows),
        "mean_latency_s": mean(m["latency_ms"] for m in metrics) / 1000,
        "mean_overhead_ms": mean(m["overhead_ms"] for m in metrics),
        "energy_wh": sum(m["energy_wh"] for m in metrics),
    }


def question_families(ids: list[str]) -> list[list[int]]:
    """Group the positions of each base question with its paraphrases and near misses."""
    refs = {record.id: record.ref or record.id for record in load_records("test")}
    families: dict[str, list[int]] = {}
    for position, record_id in enumerate(ids):
        families.setdefault(refs[record_id], []).append(position)
    return list(families.values())


def compare(name: str, baseline: str) -> dict[str, Any]:
    """Return paired bootstrap 95% intervals for accuracy change and energy saving."""
    ours, theirs = load_rows(name), load_rows(baseline)

    def column(rows: list[dict[str, Any]], *keys: str) -> NDArray[np.float64]:
        values = rows
        for key in keys:
            values = [value[key] for value in values]
        return np.array(values, dtype=np.float64)

    accuracy = column(ours, "correct") - column(theirs, "correct")
    energy, base_energy = (column(r, "metrics", "energy_wh") for r in (ours, theirs))
    families = question_families([row["id"] for row in ours])
    picks = np.random.default_rng(0).integers(0, len(families), size=(RESAMPLES, len(families)))

    def resample(values: NDArray[np.float64]) -> NDArray[np.float64]:
        totals = np.array([values[family].sum() for family in families])
        return np.asarray(totals[picks].sum(axis=1), dtype=np.float64)

    accuracy_samples = resample(accuracy) / resample(np.ones(len(ours)))
    saving_samples = 1 - resample(energy) / resample(base_energy)
    accuracy_interval = np.percentile(accuracy_samples, [2.5, 97.5]).tolist()
    saving_interval = np.percentile(saving_samples, [2.5, 97.5]).tolist()
    return {
        "accuracy_change": float(accuracy.mean()),
        "accuracy_change_ci95": accuracy_interval,
        "energy_saving": float(1 - energy.sum() / base_energy.sum()),
        "energy_saving_ci95": saving_interval,
        "saves_energy": saving_interval[0] > 0,
        "quality_within_margin": accuracy_interval[0] > -QUALITY_MARGIN,
    }


def to_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "| Configuration | Accuracy | Input tokens | Output tokens | Model calls "
        "| Large answers | Cache hits (wrong) | Latency (s) | Overhead (ms) "
        "| Energy (Wh, est.) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in summary["configurations"].items():
        lines.append(
            f"| {name} | {row['accuracy']:.1%} | {row['input_tokens']} "
            f"| {row['output_tokens']} | {row['model_calls']} | {row['large_answers']} "
            f"| {row['cache_hits']} ({row['wrong_cache_answers']}) "
            f"| {row['mean_latency_s']:.2f} | {row['mean_overhead_ms']:.1f} "
            f"| {row['energy_wh']:.2f} |"
        )
    lines += [
        "",
        "| Full system compared with | Accuracy change, points (95% CI) "
        "| Energy saving (95% CI) | Saves energy | Quality within margin |",
        "|---|---:|---:|---|---|",
    ]
    for name, row in summary["full_compared_with"].items():
        low, high = (100 * value for value in row["accuracy_change_ci95"])
        saving_low, saving_high = row["energy_saving_ci95"]
        lines.append(
            f"| {name} | {100 * row['accuracy_change']:+.1f} ({low:+.1f} to {high:+.1f}) "
            f"| {row['energy_saving']:.1%} ({saving_low:.1%} to {saving_high:.1%}) "
            f"| {'yes' if row['saves_energy'] else 'no'} "
            f"| {'yes' if row['quality_within_margin'] else 'not shown'} |"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    summary = {
        "configurations": {name: describe(name) for name in CONFIGS},
        "full_compared_with": {name: compare("full", name) for name in BASELINES},
    }
    write_json(RESULTS_DIR / "summary.json", summary)
    table = to_markdown(summary)
    (RESULTS_DIR / "summary.md").write_text(table)
    print(table)


if __name__ == "__main__":
    main()
