"""Compare sensor and CodeCarbon power while idle and under each model (macOS laptops only)."""

import argparse
import plistlib
import subprocess
import threading
import time
from dataclasses import asdict, dataclass
from itertools import count
from statistics import mean

from codecarbon import OfflineEmissionsTracker

from evaluation import ANSWER_INSTRUCTION, load_records, provenance, write_json
from optiroute.config import POWER_PATH, Settings
from optiroute.llm import OllamaClient

_POLL_SECONDS = 2
# The sensor refreshes about once a minute, so early readings may describe the previous state.
_SETTLE_SECONDS = 75
# Mirrored order, so that slow heating or cooling affects both models about equally.
_LOAD_ORDER = ("small", "large", "large", "small")


@dataclass(frozen=True)
class Block:
    state: str
    sensor_watts: list[float]
    codecarbon_watts: float
    output_tokens_per_second: float | None


def read_sensor() -> tuple[int, float]:
    """Return the reading's timestamp and the whole-laptop power in watts."""
    output = subprocess.run(
        ["ioreg", "-a", "-r", "-n", "AppleSmartBattery"], capture_output=True, check=True
    ).stdout
    battery = plistlib.loads(output)[0]
    return int(battery["UpdateTime"]), battery["PowerTelemetryData"]["SystemLoad"] / 1000


def sample_sensor(seconds: float) -> list[float]:
    time.sleep(_SETTLE_SECONDS)
    start, readings = time.time(), dict[int, float]()
    while time.time() - start < seconds:
        updated, watts = read_sensor()
        if updated >= start:
            readings[updated] = watts
        time.sleep(_POLL_SECONDS)
    return list(readings.values())


class LoadGenerator:
    """Keeps one model busy with development questions."""

    def __init__(self, client: OllamaClient, model: str, prompts: list[str]) -> None:
        self._client, self._model, self._prompts = client, model, prompts
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run)
        self._error: Exception | None = None
        self._tokens = 0
        self._seconds = 0.0

    def __enter__(self) -> "LoadGenerator":
        self._thread.start()
        return self

    def __exit__(self, *_: object) -> None:
        self._stop.set()
        self._thread.join()

    def tokens_per_second(self) -> float:
        if self._error or not self._seconds:
            raise RuntimeError(f"load generation failed for {self._model}") from self._error
        return self._tokens / self._seconds

    def _run(self) -> None:
        try:
            for number in count():
                if self._stop.is_set():
                    return
                prompt = self._prompts[number % len(self._prompts)]
                result = self._client.generate(self._model, prompt, ANSWER_INSTRUCTION)
                self._tokens += result.output_tokens
                self._seconds += result.seconds
        except Exception as error:
            self._error = error


def measure(state: str, seconds: float, load: LoadGenerator | None = None) -> Block:
    tracker = OfflineEmissionsTracker(
        country_iso_code="IND", log_level="error", output_methods=[], measure_power_secs=5
    )
    tracker.start()
    if load:
        with load:
            readings = sample_sensor(seconds)
    else:
        readings = sample_sensor(seconds)
    tracker.stop()
    data = tracker.final_emissions_data
    codecarbon_watts = data.energy_consumed * 1000 * 3600 / data.duration
    speed = load.tokens_per_second() if load else None
    block = Block(state, readings, codecarbon_watts, speed)
    print(block, flush=True)
    return block


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=240, help="sampling time per block")
    parser.add_argument("--warm-up", type=float, default=300, help="load time before measuring")
    arguments = parser.parse_args()
    settings = Settings()
    client = OllamaClient(settings)
    prompts = [record.prompt for record in load_records("dev")]
    models = {"small": settings.small_model, "large": settings.large_model}
    blocks = [measure("idle", arguments.seconds)]
    with LoadGenerator(client, models["large"], prompts):
        time.sleep(arguments.warm_up)
    for state in _LOAD_ORDER:
        load = LoadGenerator(client, models[state], prompts)
        blocks.append(measure(state, arguments.seconds, load))
    readings: dict[str, list[float]] = {}
    for block in blocks:
        readings.setdefault(block.state, []).extend(block.sensor_watts)
    if any(len(block.sensor_watts) < 2 for block in blocks):
        raise RuntimeError("too few sensor readings; increase --seconds")
    result = {
        "method": "AppleSmartBattery SystemLoad: whole laptop, including the screen",
        "blocks": [asdict(block) for block in blocks],
        "mean_watts": {state: mean(values) for state, values in readings.items()},
        "provenance": provenance(settings),
    }
    write_json(POWER_PATH, result)


if __name__ == "__main__":
    main()
