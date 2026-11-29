import subprocess
import sys

_SCRIPT = """
import numpy as np
import optiroute.pipeline
import torch
from sklearn.linear_model import LogisticRegression

torch.set_num_threads(4)
for _ in range(3):
    torch.rand(800, 800) @ torch.rand(800, 800)
    LogisticRegression().fit(np.random.rand(200, 8), np.arange(200) % 2)
print("finished")
"""


def test_pipeline_torch_and_sklearn_run_together_without_aborting() -> None:
    result = subprocess.run(
        [sys.executable, "-c", _SCRIPT],
        capture_output=True,
        text=True,
        check=False,
        env={"PYTHONPATH": "src", "PATH": "/usr/bin:/bin"},
    )
    assert result.returncode == 0, result.stderr
    assert "finished" in result.stdout
