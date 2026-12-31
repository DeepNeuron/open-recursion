import json
from itertools import combinations
from pathlib import Path

from research.parallax.forgotten_knowledge import enumerate_tasks as a


def test_frozen_report_and_message_prices():
    report = json.loads(Path(a.__file__).with_name("counts.json").read_text())
    assert json.loads(json.dumps(a.report())) == report
    for n, rows in enumerate(report["by_size_then_budget"]):
        for row in rows:
            assert sum(row["scores"].values()) == (1, 35, 595, 6545)[n]
    odd = report["menus"]["(1, 1, 3, 3)"]
    assert (odd["min_positive"], odd["min_full"]) == (2, 6)
    assert report["menus"]["(2, 2, 2, 2)"]["min_positive"] is None


def test_robust_and_fragile_archives():
    gross = lambda marks: 4 - a.worst(a.cells(marks))[4]
    robust, fragile = (15, 23, 27), (15, 51, 85)
    assert [gross(p) for p in combinations(robust, 2)] == [2, 2, 2]
    assert [gross(p) for p in combinations(fragile, 2)] == [0, 0, 0]
    assert gross(fragile) == 4
    assert gross(()) == 0  # one provenance failure can erase the entire archive


def test_no_teacher_no_alignment_and_constant_future():
    # Every fixed response has some balanced target on which it fails at least half.
    for action in range(256):
        assert max((action ^ t).bit_count() for t in a.BALANCED) >= 4
    assert a.worst(a.cells((15, 23)))[0] == 0
    # A decoder calibrated to the mark itself is wrong everywhere if labels reverse.
    assert 15 in a.BALANCED and (15 ^ (255 ^ 15)).bit_count() == 8


def test_weight_and_recoding_controls():
    # Two singletons and two triples. Every triple has one positive of weight two.
    weights = ((1,), (1,), (2, 1, 1), (2, 1, 1))
    correct_positive = sum(group[0] for group in weights)
    total = sum(map(sum, weights))
    errors = sum(min(g[0], sum(g[1:])) for g in weights)
    assert errors == min(correct_positive, total - correct_positive) == 4
    # If an arbitrary binary code is free to construct, an isolated case suffices.
    assert a.worst(a.cells((1,)))[4] == 3
    assert a.worst(a.cells((15,)))[4] == 4
