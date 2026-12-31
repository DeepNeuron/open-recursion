import json
import subprocess
import sys
from itertools import product
from pathlib import Path

from research.agpi_zero_009.ecology import measure, solve
from research.agpi_zero_009.independent import audit, equality_cases

ROOT = Path(__file__).resolve().parents[1] / "research/agpi_zero_009"
DATA = json.loads((ROOT / "report.json").read_text())


def test_registered_replay_and_reverse_search():
    assert subprocess.check_output([sys.executable, str(ROOT / "experiment.py")]) == (
        ROOT / "report.json").read_bytes()
    audit(DATA)
    equality_cases(DATA)


def test_direct_small_census_including_unreachable_entries():
    # No factorization or label symmetry. Expand into 4-wide tables for scoring.
    results = []
    for code in product(range(2), repeat=4):
        for a, b in product(product(range(2), repeat=2), repeat=2):
            for d in product(range(4), repeat=2):
                pad = (0, 0)
                results.append(measure(code + a + pad + b + pad + d + pad)[0])
    low = min(results)
    assert solve(2) == {"loss": low, "tables": results.count(low), "joint": 0}


def test_signature_needs_cue_dependent_loss_of_information():
    code = (0, 1, 2, 3)
    optimum = code + (0, 1, 0, 3) + (0, 0, 2, 3) + code
    assert measure(optimum) == (26, True, 0, 2)
    assert measure(code * 4) == (30, False, 0, 0)
    assert measure((0,) * 16) == (164, False, 4, 4)
    assert not measure(code + (0, 1, 0, 3) * 2 + code)[1]
    assert DATA["worlds"]["primary"] == {"loss": 26, "tables": 576, "joint": 576}
    assert all(row["joint"] == 0 for name, row in DATA["worlds"].items() if name != "primary")


def test_seed_accounting():
    for arm in DATA["populations"].values():
        assert len(arm["by_seed"]) == 32
        scores = [measure(tuple(map(int, x["table"]))) for x in arm["by_seed"]]
        assert arm["optimal"] == sum(s[0] == 26 for s in scores)
        assert arm["joint"] == sum(s[1] for s in scores)


def test_exploratory_seed_three_plateau():
    t = tuple(map(int, DATA["populations"]["selected"]["by_seed"][3]["table"]))
    neighbors = [t[:j] + (x,) + t[j+1:] for j in range(16) for x in range(4) if x != t[j]]
    losses = [measure(n)[0] for n in neighbors]
    assert len(losses) == 48 and min(losses) == 28 and losses.count(28) == 3
    neutral = t[:15] + (2,)
    improved = neutral[:8] + (3,) + neutral[9:]
    assert measure(neutral)[0] == 28 and measure(improved)[0] == 26
