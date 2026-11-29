"""Explore the saved test runs after the planned analysis. Nothing here was planned in advance."""

import json
from collections import Counter
from statistics import mean
from typing import Any

from evaluation import RESULTS_DIR, Record, load_records, write_json
from run_test import CONFIGS
from summarize import compare, load_rows

Row = dict[str, Any]
# The same limit as the validator.
REPEAT_LIMIT = 4


def question_key(record: Record) -> str:
    """Return an id shared by a base question and its paraphrase, but not by its near miss."""
    return record.ref if record.kind == "paraphrase" and record.ref else record.id


def describe_cache(rows: list[Row], records: dict[str, Record]) -> dict[str, Any]:
    """Separate matches to the wrong question from right matches with a wrong stored answer."""
    stored = {row["optimization"]["optimized"]: row["id"] for row in rows if row["stored"]}
    hits = [row for row in rows if row["source"] == "cache"]
    right = [
        row
        for row in hits
        if question_key(records[row["id"]])
        == question_key(records[stored[row["cache"]["matched_prompt"]]])
    ]
    paraphrases = [row for row in rows if records[row["id"]].kind == "paraphrase"]
    return {
        "hits_by_kind": dict(Counter(records[row["id"]].kind for row in hits)),
        "right_matches": len(right),
        "wrong_matches": len(hits) - len(right),
        "right_matches_with_wrong_answer": sum(not row["correct"] for row in right),
        "checks": sum(row["cache"]["checks"] for row in rows),
        "paraphrases": len(paraphrases),
        "paraphrases_missed": sum(row["source"] != "cache" for row in paraphrases),
        "paraphrases_missed_without_stored_original": sum(
            row["source"] != "cache" and records[row["id"]].ref not in stored.values()
            for row in paraphrases
        ),
    }


def describe_sources(rows: list[Row], plain: list[Row]) -> dict[str, Any]:
    """Compare each answer source in a system with `large_plain` on the same questions."""
    groups: dict[str, list[tuple[Row, Row]]] = {}
    for row, plain_row in zip(rows, plain, strict=True):
        groups.setdefault(row["source"], []).append((row, plain_row))
    return {
        source: {
            "questions": len(pairs),
            "correct": sum(row["correct"] for row, _ in pairs),
            "large_plain_correct": sum(other["correct"] for _, other in pairs),
            "output_tokens": sum(row["metrics"]["output_tokens"] for row, _ in pairs),
            "large_plain_output_tokens": sum(o["metrics"]["output_tokens"] for _, o in pairs),
            "energy_wh": sum(row["metrics"]["energy_wh"] for row, _ in pairs),
            "large_plain_energy_wh": sum(o["metrics"]["energy_wh"] for _, o in pairs),
        }
        for source, pairs in groups.items()
    }


def compare_repeats(first: list[Row], second: list[Row]) -> dict[str, Any]:
    """Show timing noise between two systems that gave the same answers."""
    energy = [sum(row["metrics"]["energy_wh"] for row in rows) for rows in (first, second)]
    return {
        "identical_answers": sum(
            a["answer"] == b["answer"] for a, b in zip(first, second, strict=True)
        ),
        "energy_wh": energy,
        "energy_difference": energy[0] / energy[1] - 1,
    }


def repeats_only_formatting(row: Row) -> bool:
    """Return whether only lines without letters or digits, such as `$$`, caused the flag."""
    lines = Counter(line.strip() for line in row["answer"].splitlines() if line.strip())
    repeated = [line for line, count in lines.items() if count >= REPEAT_LIMIT]
    return row["validation"]["issues"] == ["the answer repeats itself"] and not any(
        character.isalnum() for line in repeated for character in line
    )


def describe_validation(rows: list[Row]) -> dict[str, int]:
    """Count flagged final answers, how many were wrong, and wrong answers it missed."""
    checked = [row for row in rows if row["validation"] is not None]
    flagged = [row for row in checked if not row["validation"]["passed"]]
    return {
        "checked": len(checked),
        "flagged": len(flagged),
        "flagged_and_wrong": sum(not row["correct"] for row in flagged),
        "flagged_only_for_formatting": sum(repeats_only_formatting(row) for row in flagged),
        "flagged_only_for_formatting_and_correct": sum(
            repeats_only_formatting(row) and row["correct"] for row in flagged
        ),
        "flagged_as_cut_off": sum(
            "cut off" in " ".join(row["validation"]["issues"]) for row in flagged
        ),
        "flagged_large_answers": sum(row["source"] == "large" for row in flagged),
        "wrong_but_not_flagged": sum(
            not row["correct"] and row["validation"]["passed"] for row in checked
        ),
        "escalated": sum(row["escalated"] for row in rows),
    }


def main() -> None:
    records = {record.id: record for record in load_records("test")}
    rows = {name: load_rows(name) for name in CONFIGS}
    result = {
        "note": "Exploratory analysis, written after the test results were seen.",
        "large_direct_compared_with_large_plain": compare("large_direct", "large_plain"),
        "cache": {
            name: describe_cache(rows[name], records)
            for name, options in CONFIGS.items()
            if options.cache
        },
        "sources": {
            name: describe_sources(rows[name], rows["large_plain"])
            for name in ("full", "no_strategy")
        },
        "full_compared_with_no_validate": compare_repeats(rows["full"], rows["no_validate"]),
        "validation": {name: describe_validation(r) for name, r in rows.items()},
        "mean_accuracy_by_kind": {
            name: {
                kind: mean(row["correct"] for row in r if records[row["id"]].kind == kind)
                for kind in ("base", "paraphrase", "near_miss")
            }
            for name, r in rows.items()
        },
    }
    write_json(RESULTS_DIR / "exploratory.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
