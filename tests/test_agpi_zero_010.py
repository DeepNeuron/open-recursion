import json
from pathlib import Path
import subprocess
import sys

from research.agpi_zero_010.accessibility import control
from research.agpi_zero_010.capacity import scores, recovery
from research.agpi_zero_010.independent import check

ROOT = Path(__file__).resolve().parents[1] / "research/agpi_zero_010"
DATA = json.loads((ROOT / "report.json").read_text())


def test_replay_and_reverse():
    assert subprocess.check_output([sys.executable, str(ROOT / "capacity.py")]) == (
        ROOT / "report.json").read_bytes()
    check(DATA)


def test_forecast_fee_and_reversal():
    curves = DATA["early_late"]
    assert curves == [[164, 164], [28, 92], [26, 59], [24, 26]]
    costs = scores(curves)
    assert costs[1, 2, 4] == min(costs.values()) == 1242
    assert costs[0, 4, 1] == costs[0, 4, 4] == 1300
    assert min(scores(curves, fee=5).values()) == 1300
    assert scores(curves, 1)[1, 2, 4] == DATA["frozen_reversed_x20"] == 1738
    assert min(scores(curves, 1).values()) == 1242


def test_thresholds_and_ties():
    curves = DATA["early_late"]
    for price, uses, winners in ((35, 2, {2, 3, 4}), (104, 1, {1, 2}), (105, 1, {1})):
        cost = scores(curves, price=price, uses=uses)
        fixed = [cost[0, k, 1] for k in range(1, 5)]
        assert {i+1 for i, x in enumerate(fixed) if x == min(fixed)} == winners


def test_modes_and_exploratory_encoding_control():
    for key, q in (("primary", 9), ("neutral", 9), ("chance", 5), ("reversed", 1)):
        arm = DATA["arms"][key]
        assert len(arm["by_seed"]) == 32
        assert all(1 <= r[1] <= 64 and 1 <= r[2] <= 4 for r in arm["by_seed"])
        best = min(scores(DATA["early_late"], q).values())
        assert arm["hits"] == sum(row[3] == best for row in arm["by_seed"])
    assert control(DATA) == {
        9: {"barrier_x20": 40, "mirrored_barrier_x20": 0, "mirrored_hits": 32},
        1: {"barrier_x20": 0, "mirrored_barrier_x20": 40, "mirrored_hits": 5},
    }


def test_identified_survivor_only():
    assert recovery() == {"one_survivor": ["0110", "1001"], "erased": [],
                          "wrong_survivor_errors_of_8": {"0110": 8, "1001": 8}}
