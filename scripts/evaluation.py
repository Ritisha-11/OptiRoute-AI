"""Dataset loading, grading and provenance shared by the evaluation scripts."""

import hashlib
import json
import platform
import re
import subprocess
import unicodedata
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from typing import Any, Literal

import httpx

from optiroute.config import PROJECT_ROOT, Settings

DATA_DIR = PROJECT_ROOT / "eval" / "data"
RESULTS_DIR = PROJECT_ROOT / "results"
ANSWER_INSTRUCTION = (
    "End your reply with one final line in exactly this form: 'Answer: <answer>'. "
    "Give only the final answer there: a plain number, an option letter, or a few words."
)

_ANSWER_LINE = re.compile(r"answer\s*[:=]\s*(.+)", re.IGNORECASE)
_NUMBER = re.compile(r"-?\d+(?:,\d{3})*(?:\.\d+)?|-?\.\d+")
_FRACTION = re.compile(r"(-?\d+)\s*/\s*(\d+)")
_PACKAGES = ("codecarbon", "faiss-cpu", "numpy", "scikit-learn", "sentence-transformers", "torch")


@dataclass(frozen=True)
class Record:
    id: str
    kind: Literal["base", "paraphrase", "near_miss"]
    ref: str | None
    style: Literal["concise", "verbose"]
    category: str
    prompt: str
    answer_type: Literal["number", "choice", "text"]
    answer: float | str | list[str]


def load_records(split: Literal["dev", "test"]) -> list[Record]:
    lines = (DATA_DIR / f"{split}.jsonl").read_text().splitlines()
    return [Record(**json.loads(line)) for line in lines if line.strip()]


def is_correct(record: Record, reply: str) -> bool:
    """Grade the last answer line, or the last non-empty line if there is none."""
    plain = (
        unicodedata.normalize("NFC", reply)
        .replace("*", "")
        .replace("$", "")
        .replace("−", "-")
        .replace("’", "'")
    )
    found = _ANSWER_LINE.findall(plain)
    lines = [line for line in plain.splitlines() if line.strip()]
    final = (found or lines or [""])[-1].strip()
    if record.answer_type == "number":
        return _matches_number(final, float(str(record.answer)))
    if record.answer_type == "choice":
        letter = re.match(r"\(?(?:option\s+)?([A-D])\b", final, re.IGNORECASE)
        return letter is not None and letter.group(1).upper() == record.answer
    accepted = record.answer if isinstance(record.answer, list) else [str(record.answer)]
    text = final.lower()
    accepted = [unicodedata.normalize("NFC", option) for option in accepted]
    return any(re.search(rf"(?<!\w){re.escape(option)}(?!\w)", text) for option in accepted)


def _matches_number(text: str, expected: float) -> bool:
    fraction = _FRACTION.search(text)
    if fraction and int(fraction.group(2)):
        value = int(fraction.group(1)) / int(fraction.group(2))
    else:
        numbers = _NUMBER.findall(text)
        if not numbers:
            return False
        value = float(numbers[0].replace(",", ""))
    return abs(value - expected) <= max(0.005, abs(expected) * 1e-4)


def provenance(settings: Settings) -> dict[str, Any]:
    tags = httpx.get(f"{settings.ollama_url}/api/tags", timeout=10).json()["models"]
    digests = {model["name"]: model["digest"] for model in tags}
    ollama = httpx.get(f"{settings.ollama_url}/api/version", timeout=10).json()["version"]
    return {
        "created_at": datetime.now(UTC).isoformat(),
        "git_commit": _command("git", "rev-parse", "HEAD"),
        "uncommitted_code_changes": bool(
            _command("git", "status", "--porcelain", "--", "src", "scripts", "config", "eval")
        ),
        "settings": asdict(settings),
        "model_digests": {
            name: digests.get(name) for name in (settings.small_model, settings.large_model)
        },
        "data_sha256": {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(DATA_DIR.glob("*.jsonl"))
        },
        "ollama": ollama,
        "python": platform.python_version(),
        "packages": {name: version(name) for name in _PACKAGES},
        "machine": _command("sysctl", "-n", "machdep.cpu.brand_string"),
        "macos": platform.mac_ver()[0],
        "power_source": _command("pmset", "-g", "batt").splitlines()[0],
    }


def write_json(path: Path, content: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(content, indent=2) + "\n")
    temporary.replace(path)


def _command(*arguments: str) -> str:
    return subprocess.run(
        arguments, capture_output=True, text=True, check=True, cwd=PROJECT_ROOT
    ).stdout.strip()
