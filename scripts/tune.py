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
from optiroute.cache import MatchCheck
from optiroute.config import ROUTER_PATH, TUNED_PATH, Settings
from optiroute.embeddings import SentenceEmbedder
from optiroute.llm import OllamaClient
from optiroute.matching import compare_questions
from optiroute.router import prompt_features

CACHE_THRESHOLDS = [round(0.50 + 0.05 * step, 2) for step in range(10)]
CHECKS_PATH = RESULTS_DIR / "dev" / "cache_checks.jsonl"
CACHE_OFF = 1.01
ROUTER_THRESHOLDS = [round(0.05 * step, 2) for step in range(21)]
MAX_ACCURACY_LOSS = 0.02
FOLDS = 5


def load_runs() -> dict[str, dict[str, dict[str, Any]]]:
    runs: dict[str, dict[str, dict[str, Any]]] = {}
    for line in (RESULTS_DIR / "dev" / "model_runs.jsonl").read_text().splitlines():
        row = json.loads(line)
        runs.setdefault(row["config"], {})[row["id"]] = row
    return runs


class SavedChecker:
    """Checks matches with the large model, saving each verdict so tuning can be resumed."""

    def __init__(self, settings: Settings) -> None:
        self._llm = OllamaClient(settings)
        self._model = settings.large_model
        self._verdicts: dict[tuple[str, str], bool] = {}
        if CHECKS_PATH.exists():
            for line in CHECKS_PATH.read_text().splitlines():
                row = json.loads(line)
                self._verdicts[row["stored"], row["asked"]] = row["same"]

    def __call__(self, stored: str, asked: str) -> bool:
        if (stored, asked) not in self._verdicts:
            same, generation = compare_questions(self._llm, self._model, stored, asked)
            self._verdicts[stored, asked] = same
            row = {"stored": stored, "asked": asked, "same": same, "seconds": generation.seconds}
            with CHECKS_PATH.open("a") as file:
                file.write(json.dumps(row) + "\n")
        return self._verdicts[stored, asked]


def accept_all(stored: str, asked: str) -> bool:
    return True


def tune_cache(records: list[Record], texts: list[str], settings: Settings) -> dict[str, Any]:
    """Pick the most correct hits with no wrong hits; break ties with the higher threshold."""
    embedder = SentenceEmbedder(settings)
    vectors = dict(zip(texts, embedder.encode(texts), strict=True))

    class Precomputed:
        def encode(self, batch: list[str]) -> NDArray[np.float32]:
            return np.stack([vectors[text] for text in batch])

    checkers: dict[str, MatchCheck] = {
        "model_checked": SavedChecker(settings),
        "similarity_only": accept_all,
    }
    chosen: dict[str, Any] = {}
    sweeps: dict[str, Any] = {}
    for name, checker in checkers.items():
        replays = [
            replay_cache(
                records, texts, Precomputed(), threshold, settings.cache_candidates, checker
            )
            for threshold in CACHE_THRESHOLDS
        ]
        safe = [replay for replay in replays if replay.wrong_hits == 0 and replay.correct_hits]
        best = max(safe, key=lambda r: (r.correct_hits, r.threshold), default=None)
        chosen[name] = asdict(best) if best else None
        sweeps[name] = [asdict(replay) for replay in replays]
    return {"chosen": chosen, "sweep": sweeps}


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
    router, classifier = tune_router(records, texts, runs)
    ROUTER_PATH.parent.mkdir(exist_ok=True)
    joblib.dump(classifier, ROUTER_PATH)
    checked = cache["chosen"]["model_checked"]
    tuned = {
        "cache_threshold": checked["threshold"] if checked else CACHE_OFF,
        "router_threshold": router["chosen"]["threshold"],
    }
    write_json(TUNED_PATH, tuned)
    report = {"cache": cache, "router": router, "provenance": provenance(settings)}
    write_json(RESULTS_DIR / "dev" / "tuning.json", report)
    print(json.dumps({"tuned": tuned, "cache": cache["chosen"]}, indent=2))
    print(json.dumps({k: v for k, v in router.items() if k != "sweep"}, indent=2))


if __name__ == "__main__":
    main()
