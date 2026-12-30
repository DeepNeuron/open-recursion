"""Adversarial checks for the exact three-channel theorem exchange."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import pytest

from research.anabasis003 import inverse, panel, relay

HERE = Path(panel.__file__).parent


def test_replay_and_inverse_enumeration():
    assert json.dumps(panel.report(), indent=2, sort_keys=True) + "\n" == (
        HERE / "report.json").read_text()
    assert inverse.verify(panel.trials) == 6912
    for depth in range(3):
        rows = panel.census(depth)
        assert rows["counts"]["wrong"] == 0
        assert rows["ambiguous_first_slots"] == ([] if depth == 2 else [0, 1, 2])


def test_classes_against_physical_histograms():
    for d in range(3):
        groups = {}
        for a, b in product(range(8), repeat=2):
            key = (a.bit_count(), b.bit_count())
            if d == 2:
                key += ((a & b).bit_count(),)
            groups.setdefault(key, []).append((a, b))
        assert panel.classes(d) == sorted(map(tuple, groups.values()))
        assert len(groups) == (20 if d == 2 else 16)


def test_feature_search_has_an_algebraic_control():
    successes = []
    for code in range(16):
        u, v, w, z = [(code >> i) & 1 for i in range(4)]
        if u - v - w + z != 0:
            successes.append(code)
    assert relay.discover() == successes
    for a, b in product(range(8), repeat=2):
        neither = relay.feature(min(successes), a, b)
        assert a.bit_count() + b.bit_count() + neither == 3 + (a & b).bit_count()


def test_existence_does_not_choose_a_proof():
    assert relay.exchange(3, 6, ()) == ("yes", frozenset())
    assert relay.exchange(1, 1, ()) == ("unknown", frozenset())
    assert relay.exchange(1, 1, [(0, 0)]) == ("yes", {(0, 0)})
    assert relay.exchange(1, 1, [(0, 1)]) == ("no", frozenset())


def test_repetition_contradiction_and_shared_miscalibration():
    assert relay.repair([(0, 1)] * 10) == relay.repair([(0, 1)])
    for events in ([(0, 1), (0, 0)], [(0, 2), (1, 2)], [(3, 1)]):
        with pytest.raises(ValueError):
            relay.repair(events)
    with pytest.raises(ValueError):
        relay.decide(1, 1, ())
    # Under the true identity, both reports below name the same false swap.
    assert relay.exchange(1, 2, [(0, 1), (1, 0)]) == ("yes", {(0, 1)})
    assert panel.corrupt() == {"correct": 1488, "false_yes": 216, "false_no": 216}


def test_pinned_evaluator_and_all_application_pairs():
    data = json.loads((HERE / "projection.json").read_text())
    assert data["comparisons"] == 3
    assert data["routes_sha256"] == sha256((HERE / "Routes.lean").read_bytes()).hexdigest()
    assert data["slots"] == dict(alpha=[4, 7], beta=[5, 8], gamma=[6, 9])
    for i, j in product(range(3), repeat=2):
        result, pairs = relay.exchange(1 << i, 1 << j, [(0, 0), (1, 1)])
        assert (result == "yes") == (i == j)
        assert bool(pairs) == (i == j)
