"""Adversarial checks for PRE-9421, including independent menu checks."""
from itertools import combinations
from pathlib import Path
import json

import pytest

from research.hephaestus021 import closure as c


def test_registered_results():
    report = c.report()
    saved = Path(__file__).resolve().parents[1] / "research/hephaestus021/report.json"
    assert json.loads(json.dumps(report)) == json.loads(saved.read_text())
    assert report["worlds"] == report["unique_clean_seven_under_two"] == 70
    assert report["A_implies_Q_violations"] == []
    assert (report["A_true"], report["Q_true"]) == (9, 15)
    for label, target in [("separate", (4, 0)), ("shared", (60, 13))]:
        for n, ambiguous in zip(("six", "seven"), target):
            info = report["panels"][label][n]
            assert not info["confusion_mismatches"]
            assert info["counts"]["Q"]["open"] == 0
            assert info["counts"]["A"]["open"] == ambiguous


def test_pre_filtering_eliminates_the_counterexample():
    cell = c.compatible((2, 2, 1, 1, 1, 1))
    assert set(cell) == {(1, 1, 0, 0), (0, 0, 1, 1)}
    assert sorted(map(c.moment, cell)) == [11, 15]
    assert c.verdict(cell, c.accurate) == "yes"
    assert c.verdict(cell, c.assumption) == "open"
    assert c.verdict(list(filter(c.assumption, cell)), c.assumption) == "yes"


def test_seventh_channel_can_itself_be_wrong():
    reading = (2, 0, 1, 1, 1, 1, 0)
    assert c.compatible(reading) == [(1, 1, 0, 0)]
    assert (0, 0, 1, 1) in c.compatible(reading, shared=True)
    assert c.verdict(c.compatible(reading, shared=True), c.assumption) == "open"


def test_two_bad_channels_can_reverse_the_decision():
    reading = (0, 3, 0, 0, 0, 0, 0)
    narrow = c.compatible(reading)
    wider = c.compatible(reading, 2)
    assert narrow == [(0, 0, 0, 0)]
    assert (0, 0, 0, 3) in wider
    assert c.verdict(narrow, c.accurate) == "yes"
    assert c.verdict(wider, c.accurate) == "open"


def test_inconsistent_is_not_approval():
    cell = c.compatible((4,) * 7)
    assert not cell
    assert c.verdict(cell, c.assumption) == "inconsistent"
    assert c.verdict(cell, c.accurate) == "inconsistent"


@pytest.mark.parametrize("r", [(0,) * 3, (0,) * 5 + (5,), (-1,) * 7])
def test_reject_non_readings(r):
    with pytest.raises(ValueError):
        c.compatible(r)


@pytest.mark.parametrize("shared", [False, True])
def test_minima_by_erasing_two_sources(shared):
    # Alternative test. Delete the two candidate faulty blocks, then
    # partition by exact remaining replies. No disagreement masks.
    groups = ((0, 1), (2, 3), (4, 5)) if shared else tuple((i,) for i in range(6))
    groups += tuple((i,) for i in range(6, 10))
    erasures = [set(a + b) for a, b in combinations(groups, 2)]
    rows = [(c.signals(w), (c.assumption(w), c.accurate(w), w)) for w in c.WORLDS]
    expected = c.minima(shared)
    for j, label in enumerate(("A", "Q", "state")):
        size = expected[label]["size"]
        # Separation is monotone in the menu, so size-1 suffices for minimality.
        def separates(menu):
            for removed in erasures:
                kept = [i for i in menu if i not in removed]
                seen = {}
                for row, labels in rows:
                    key = tuple(row[i] for i in kept)
                    if seen.setdefault(key, labels[j]) != labels[j]:
                        return False
            return True

        assert not any(separates(m) for m in combinations(range(10), size - 1))
        winners = [m for m in combinations(range(10), size) if separates(m)]
        assert len(winners) == expected[label]["count"] > 0
        assert tuple(map(c.NAMES.index, expected[label]["example"])) in winners


def test_adaptive_followup_covers_every_seven_channel_history():
    short = c.cells(6)
    assert sum(c.verdict(cell, c.assumption) == "open" for cell in short.values()) == 4
    for reading, cell in c.cells(7).items():
        first = c.verdict(short[reading[:6]], c.assumption)
        answer = first if first != "open" else c.verdict(cell, c.assumption)
        assert answer in {"yes", "no"}
        assert all(c.assumption(w) == (answer == "yes") for w in cell)


def test_outer_model_by_two_replacements():
    from collections import Counter, defaultdict
    from itertools import product
    from research.hephaestus021.challenge import challenge

    # Work forward from latent worlds. Do not call the distance function.
    narrow = c.cells(7)
    possible = defaultdict(set)
    for w in c.WORLDS:
        for i, j in combinations(range(7), 2):
            for left, right in product(range(5), repeat=2):
                code = list(c.signals(w)[:7])
                code[i], code[j] = left, right
                possible[tuple(code)].add(w)
    rows = Counter()
    for r, inner in narrow.items():
        outer = possible[r]
        assert inner <= outer
        a, q = (c.verdict(outer, pred) for pred in (c.assumption, c.accurate))
        rows[inner == outer, a, q] += 1
    report = challenge()
    path = Path(__file__).resolve().parents[1] / "research/hephaestus021/challenge.json"
    assert report == json.loads(path.read_text())
    assert rows == {(r["at_most_one_certified"], r["A"], r["Q"]): r["reports"]
                    for r in report}
    assert sum(n for (b, _, _), n in rows.items() if b) == 1022
    assert rows[False, "yes", "yes"] == 32


@pytest.mark.parametrize(("t", "a", "q"), [(1, "yes", "yes"), (2, "open", "yes"),
                                         (3, "open", "open")])
def test_spike_witnesses(t, a, q):
    from research.hephaestus021.audit import audit
    r = (0, t, 0, 0, 0, 0, 0)
    out = audit(r, faults=2)["answers"]
    assert (out["A"]["verdict"], out["Q"]["verdict"]) == (a, q)
    for key, pred in (("A", c.assumption), ("Q", c.accurate)):
        for answer, witness in out[key]["witnesses"].items():
            w = witness["hidden"]
            assert pred(w) == (answer == "yes")
            assert c.distance(c.signals(w)[:7], r) == witness["source_count"] <= 2


def test_audit_keeps_shared_sources_together_and_rejects_bad_input():
    from research.hephaestus021.audit import audit
    r = (2, 0, 1, 1, 1, 1, 0)
    far = audit(r, shared=True)["answers"]["A"]["witnesses"]["no"]
    assert far["mismatches"] == ["34", "56"]
    assert far["source_count"] == 1
    with pytest.raises(ValueError):
        audit(r, faults=-1)
    assert not audit((4,) * 7)["answers"]["A"]["witnesses"]
