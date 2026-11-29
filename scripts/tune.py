"""Choose the cache and router settings using development data only."""

import json
from dataclasses import asdict
from typing import Any

import joblib
import numpy as np
from numpy.typing import NDArray
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from cache_replay import replay_cache
from evaluation import RESULTS_DIR, Record, load_records, provenance, write_json
from optiroute.config import ROUTER_PATH, TUNED_PATH, Settings
from optiroute.embeddings import SentenceEmbedder
from optiroute.router import prompt_features

CACHE_THRESHOLDS = [round(0.60 + 0.01 * step, 2) for step in range(40)]
ROUTER_THRESHOLDS = [round(0.05 * step, 2) for step in range(21)]
MAX_ACCURACY_LOSS = 0.02
FOLDS = 5


def load_runs() -> dict[str, dict[str, dict[str, Any]]]:
    runs: dict[str, dict[str, dict[str, Any]]] = {}
    for line in (RESULTS_DIR / "dev" / "model_runs.jsonl").read_text().splitlines():
        row = json.loads(line)
        runs.setdefault(row["config"], {})[row["id"]] = row
    return runs


def tune_cache(records: list[Record], texts: list[str], settings: Settings) -> dict[str, Any]:
    """Pick the most correct hits with no wrong hits; break ties with the higher threshold."""
    embedder = SentenceEmbedder(settings)
    vectors = dict(zip(texts, embedder.encode(texts), strict=True))

    class Precomputed:
        def encode(self, batch: list[str]) -> NDArray[np.float32]:
            return np.stack([vectors[text] for text in batch])

    replays = [
        replay_cache(records, texts, Precomputed(), threshold, check_facts)
        for check_facts in (True, False)
        for threshold in CACHE_THRESHOLDS
    ]
    chosen = {}
    for name, check_facts in (("with_detail_check", True), ("similarity_only", False)):
        safe = [r for r in replays if r.check_facts is check_facts and r.wrong_hits == 0]
        chosen[name] = (
            asdict(max(safe, key=lambda r: (r.correct_hits, r.threshold))) if safe else None
        )
    return {"chosen": chosen, "sweep": [asdict(replay) for replay in replays]}


def tune_router(
    records: list[Record], texts: list[str], runs: dict[str, dict[str, dict[str, Any]]]
) -> tuple[dict[str, Any], Any]:
    """Pick the highest threshold that keeps dev accuracy within the allowed loss."""

    def outcomes(config: str) -> NDArray[np.float64]:
        return np.array([float(runs[config][record.id]["correct"]) for record in records])

    small, large = outcomes("small_direct"), outcomes("large_step_by_step")
    reference = outcomes("large_plain")
    target = (small == 0).astype(int)
    groups = np.array([record.ref or record.id for record in records])
    features = np.stack([prompt_features(text) for text in texts])
    folds = StratifiedGroupKFold(n_splits=FOLDS, shuffle=True, random_state=0)

    def held_out(columns: NDArray[np.float64]) -> NDArray[np.float64]:
        model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
        scores = cross_val_predict(
            model, columns, target, groups=groups, cv=folds, method="predict_proba"
        )
        return np.asarray(scores[:, 1], dtype=np.float64)

    scores = held_out(features)
    sweep = []
    for threshold in ROUTER_THRESHOLDS:
        to_large = scores >= threshold
        sweep.append(
            {
                "threshold": threshold,
                "accuracy": float(np.where(to_large, large, small).mean()),
                "share_large": float(to_large.mean()),
            }
        )
    floor = float(reference.mean()) - MAX_ACCURACY_LOSS
    allowed = [point for point in sweep if point["accuracy"] >= floor - 1e-9]
    chosen = max(allowed, key=lambda point: point["threshold"]) if allowed else sweep[0]
    report = {
        "chosen": chosen,
        "met_accuracy_floor": bool(allowed),
        "accuracy_floor": floor,
        "small_failure_rate": float(target.mean()),
        "auc_router": float(roc_auc_score(target, scores)),
        "auc_length_only": float(roc_auc_score(target, held_out(features[:, :1]))),
        "dev_accuracy": {name: float(outcomes(name).mean()) for name in runs},
        "sweep": sweep,
    }
    final = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    final.fit(features, target)
    return report, final


def main() -> None:
    settings = Settings()
    records = load_records("dev")
    runs = load_runs()
    texts = [runs["small_direct"][record.id]["text"] for record in records]
    cache = tune_cache(records, texts, settings)
    if cache["chosen"]["with_detail_check"] is None:
        raise RuntimeError("no cache threshold avoids wrong hits on the development data")
    router, classifier = tune_router(records, texts, runs)
    ROUTER_PATH.parent.mkdir(exist_ok=True)
    joblib.dump(classifier, ROUTER_PATH)
    tuned = {
        "cache_threshold": cache["chosen"]["with_detail_check"]["threshold"],
        "router_threshold": router["chosen"]["threshold"],
    }
    write_json(TUNED_PATH, tuned)
    report = {"cache": cache, "router": router, "provenance": provenance(settings)}
    write_json(RESULTS_DIR / "dev" / "tuning.json", report)
    print(json.dumps({"tuned": tuned, "cache": cache["chosen"]}, indent=2))
    print(json.dumps({k: v for k, v in router.items() if k != "sweep"}, indent=2))


if __name__ == "__main__":
    main()
