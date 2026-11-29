"""Measure whole-laptop power while idle and under each model (macOS laptops only)."""

import argparse
import plistlib
import subprocess
import threading
import time
from itertools import cycle
from statistics import mean

from evaluation import ANSWER_INSTRUCTION, load_records, provenance, write_json
from optiroute.config import POWER_PATH, Settings
from optiroute.llm import OllamaClient

_POLL_SECONDS = 2
# The sensor refreshes about once a minute, so early readings may describe the previous state.
_SETTLE_SECONDS = 75


def read_sensor() -> tuple[int, float]:
    """Return the reading's timestamp and the whole-laptop power in watts."""
    output = subprocess.run(
        ["ioreg", "-a", "-r", "-n", "AppleSmartBattery"], capture_output=True, check=True
    ).stdout
    battery = plistlib.loads(output)[0]
    return int(battery["UpdateTime"]), battery["PowerTelemetryData"]["SystemLoad"] / 1000


def sample_power(seconds: float) -> list[float]:
    start = time.monotonic()
    readings: dict[int, float] = {}
    settled_after = time.time() + _SETTLE_SECONDS
    while time.monotonic() - start < _SETTLE_SECONDS + seconds:
        updated, watts = read_sensor()
        if updated >= settled_after:
            readings[updated] = watts
        time.sleep(_POLL_SECONDS)
    return list(readings.values())


def sample_under_load(
    client: OllamaClient, model: str, prompts: list[str], seconds: float
) -> list[float]:
    stop = threading.Event()
    failures: list[Exception] = []

    def generate() -> None:
        try:
            for prompt in cycle(prompts):
                if stop.is_set():
                    return
                client.generate(model, prompt, ANSWER_INSTRUCTION)
        except Exception as error:
            failures.append(error)

    worker = threading.Thread(target=generate)
    worker.start()
    try:
        readings = sample_power(seconds)
    finally:
        stop.set()
        worker.join()
    if failures:
        raise RuntimeError(f"load generation failed for {model}") from failures[0]
    return readings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=300, help="sampling time per state")
    seconds = parser.parse_args().seconds
    settings = Settings()
    client = OllamaClient(settings)
    prompts = [record.prompt for record in load_records("dev")]
    samples = {"idle": sample_power(seconds)}
    print("idle", samples["idle"], flush=True)
    for name, model in (("small", settings.small_model), ("large", settings.large_model)):
        samples[name] = sample_under_load(client, model, prompts, seconds)
        print(name, samples[name], flush=True)
    if any(len(readings) < 2 for readings in samples.values()):
        raise RuntimeError("too few sensor readings; increase --seconds")
    result = {
        "method": "AppleSmartBattery SystemLoad: whole laptop, including the screen",
        "samples_watts": samples,
        "mean_watts": {name: mean(readings) for name, readings in samples.items()},
        "provenance": provenance(settings),
    }
    write_json(POWER_PATH, result)


if __name__ == "__main__":
    main()
