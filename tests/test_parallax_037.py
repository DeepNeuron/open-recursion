"""Bind the JS evaluation to the frozen Python panel and registered inputs."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess

import pytest
import yaml

from calibration.hermes_desk.p036 import benchmark, lab, protocol

ROOT = Path(__file__).resolve().parents[1]
DESK = ROOT / "calibration/hermes_desk"


def test_input_binding():
    plan = yaml.safe_load((ROOT / "prereg/PRE-0038.yaml").read_text())
    assert sha256((DESK / "p036/calls.jsonl").read_bytes()).hexdigest() == plan["evaluation_data_sha256"]
    assert sha256((DESK / "p034/calls.jsonl").read_bytes()).hexdigest() in plan["design"]
    books, _ = protocol.replay()
    assert all(len(hist) == 3 for group in books["guarded"] for hist in group.values())


@pytest.mark.skipif(not shutil.which("node"), reason="Node required by the dedicated Lean job")
def test_search_probabilities():
    result = json.loads(subprocess.check_output(
        ["node", "calibration/hermes_desk/p037/benchmark.cjs"], cwd=ROOT))
    assert result["verified"] == 648 and result["outcome"] == "supports"
    table = result["answer"]
    assert table["uniform"] == table["flipUniform"]
    assert table["learned"] == table["flipMapped"]
    assert table["learned"]["curve"][2] == ["9039750522357997", "322517764800000"]
    assert table["flipFrozen"]["curve"][2] == ["263757087796801", "18734436864000"]
    seeds = protocol.seeds()
    for i, layout in enumerate(lab.LAYOUTS):
        for j, seat in enumerate(protocol.SEATS):
            row = table["uniform"]["cases"][i*6+j]
            assert Fraction(row[2]) == benchmark.chance(i, seeds[i][seat])
    for arm in table.values():
        cases = [list(map(Fraction, row)) for row in arm["cases"]]
        assert len(cases) == 36
        assert all(0 < a <= b <= c <= 1 for a, b, c in cases)
        for i, (n, d) in enumerate(arm["curve"]):
            assert sum(row[i] for row in cases) == Fraction(int(n), int(d))
        for i, seat in enumerate(protocol.SEATS):
            n, d = arm["roles"][seat]
            assert sum(row[2] for row in cases[i::6]) == Fraction(int(n), int(d))
