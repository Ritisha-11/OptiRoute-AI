"""Energy estimates from calibrated whole-laptop power."""

import json
from dataclasses import dataclass
from pathlib import Path

from optiroute.router import Tier

_SECONDS_PER_HOUR = 3600.0


@dataclass(frozen=True)
class PowerProfile:
    """Mean whole-laptop power, in watts, for each kind of work."""

    idle_w: float
    small_w: float
    large_w: float

    @classmethod
    def load(cls, path: Path) -> "PowerProfile | None":
        if not path.exists():
            return None
        watts = json.loads(path.read_text())["mean_watts"]
        return cls(idle_w=watts["idle"], small_w=watts["small"], large_w=watts["large"])

    def energy_wh(self, model_seconds: dict[Tier, float], overhead_seconds: float) -> float:
        """Estimate energy, counting pipeline overhead at idle power."""
        joules = (
            model_seconds["small"] * self.small_w
            + model_seconds["large"] * self.large_w
            + overhead_seconds * self.idle_w
        )
        return joules / _SECONDS_PER_HOUR
