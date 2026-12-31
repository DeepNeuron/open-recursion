"""Keep the public, dependency-free joint evidence panel in the standard suite."""

import shutil
import subprocess
from pathlib import Path

import pytest


@pytest.mark.skipif(shutil.which("node") is None, reason="requires Node.js")
def test_joint_coverage():
    panel = Path(__file__).resolve().parents[1] / "calibration" / "joint_coverage"
    subprocess.run(["node", "test.mjs"], cwd=panel, check=True, timeout=30)
