"""Independent examples and replay checks for the four-by-four study."""
from itertools import product
from pathlib import Path
import json
import subprocess
import sys

BASE = Path(__file__).resolve().parents[1] / "research/leanduet008"
X = range(4)


def ambiguity(record):
    for x, y in product(X, repeat=2):
        if not any(a != x and record(a, y) == record(x, y) for a in X):
            return False
        if not any(b != y and record(x, b) == record(x, y) for b in X):
            return False
    return True


def select(x, y):
    return (y >> (x // 2)) & 1


def test_request_then_reply():
    assert ambiguity(lambda x, y: (x // 2, select(x, y)))
    # Every two second-party types differ on at least one possible request.
    assert len({tuple(select(x, y) for x in X) for y in X}) == 4


def test_second_request_can_reconstruct():
    assert ambiguity(lambda x, y: (x // 2, select(x ^ 2, y)))
    assert not ambiguity(lambda x, y: (select(x, y), select(x ^ 2, y)))
    for x in X:
        assert len({(select(x, y), select(x ^ 2, y)) for y in X}) == 4


def test_output_only_is_not_a_conversation():
    cycle = lambda x, y: (y - x) % 4 < 2
    assert ambiguity(cycle)
    assert len({tuple(cycle(x, y) for y in X) for x in X}) == 4
    assert len({tuple(cycle(x, y) for x in X) for y in X}) == 4


def test_repetition_need_not_hurt():
    assert ambiguity(lambda x, y: (x // 2, select(x, y)) * 12)


def test_fewer_candidates_can_change_the_conclusion():
    # Restricting the right input to 0 or 1 makes a low-bit request decisive.
    assert {y for y in (0, 1) if select(0, y) == 1} == {1}


def test_finite_replay():
    r = subprocess.run([sys.executable, "audit.py"], cwd=BASE, text=True,
                       capture_output=True, check=True)
    d = json.loads(r.stdout)
    assert d == json.loads((BASE / "audit.json").read_text())
    assert d["classification"] == dict(output_only=512, dialogue=248, simultaneous=104)
    assert d["mismatches"] == []
