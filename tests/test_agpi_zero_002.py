"""Contract tests for the frozen AGPI-Zero counterfactual benchmark."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

from research.agpi_zero_002 import diagnose as d
from research.agpi_zero_002.independent import verify


def test_exhaustive_replay():
    frozen = (d.HERE / "report.json").read_bytes()
    regenerated = subprocess.check_output([sys.executable, str(d.HERE / "score.py")])
    assert regenerated == frozen
    assert verify(json.loads(frozen)) == 107


def test_identity_of_the_objective_is_not_identifiable():
    assert d.failed("0"*32) == frozenset()
    assert d.trace("0"*32, 3, 4)[0] == 0
    assert d.propose("0"*32) == (None, None)


def test_protected_law_regression():
    table = dict(d.corpus())["0/tour/24"]
    _, k = d.propose(table)
    assert k == 3
    revised = d.flip(table, k)
    assert d.failed(revised) < d.failed(table)
    assert d.trace(table, 1, 5)[0] == 6
    assert d.trace(revised, 1, 5)[0] == 7


def test_unresolved_and_conflicting_replies():
    with pytest.raises(ValueError, match="missing verdict"):
        d.diagnose("0"*32, lambda *_: None)
    with pytest.raises(ValueError, match="conflicting verdict"):
        d.diagnose("0"*32, lambda *_: False)


def test_all_single_errors_and_repeated_truths():
    gold = "01100110100101101001011010011001"
    def answer(a,b,i,pred):
        return pred == (a+b) % (2**i)
    for k in range(32):
        result, history = d.diagnose(d.flip(gold,k), answer)
        assert result == gold
        assert [s[3] for s in history if s[3] is not None] == [k]
    result, history = d.diagnose(gold, answer)
    assert result == gold and all(step[3] is None for step in history)
