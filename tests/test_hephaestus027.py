"""Audit causal recoverability, omission and the observation boundary."""
from itertools import permutations, product
import json
from pathlib import Path

import pytest

from research.hephaestus027 import challenges, independent, policy, study

ROOT = Path(__file__).resolve().parents[1] / "research/hephaestus027"


def test_registered_comparison():
    r = study.study()
    assert json.loads(json.dumps(r)) == json.loads((ROOT / "report.json").read_text())
    assert r["gap_count"] == 22224
    assert r["optimal"]["writes"] == 5
    assert all(min(s["online"]) >= 5 for s in r["summary"])


def test_symmetry_really_partitions_every_schedule():
    covered = set()
    for q in policy.schedules():
        for image in policy.ORDERS:
            table = str.maketrans("ABCD", image)
            copy = tuple("".join(sorted(pair.translate(table))) for pair in q)
            assert copy not in covered
            covered.add(copy)
    assert covered == set(permutations(policy.PAIRS))


def test_exact_gap():
    q = policy.PAIRS
    assert independent.oracle(q)((2, 4, 5), 3) == (True, False)
    assert policy.plan(q, 3)(52) is None
    assert policy.replies("ABCD", q)[:3] == policy.replies("ACBD", q)[:3]


def test_adversary_for_every_last_pair():
    for x, y in policy.PAIRS:
        r, s = sorted(set("ABCD")-{x, y})
        left, right = r+x+y+s, r+y+x+s
        q = tuple(a for a in policy.PAIRS if a != x+y)+(x+y,)
        assert policy.replies(left, q)[:5] == policy.replies(right, q)[:5]
        needs = challenges.required(left, q) | challenges.required(right, q)
        assert 5 in needs and len(needs-{5}) == 4


def test_greedy_witness():
    result = challenges.study()
    assert json.loads(json.dumps(result)) == json.loads((ROOT / "examples.json").read_text())
    assert result["identity_visible_minimum"] == 6
    assert len(result["online_records"]) == 24
    assert len(set(map(tuple, result["online_records"].values()))) > 1


@pytest.mark.parametrize("delay", range(6))
def test_full_archive_works_even_with_no_delay(delay):
    solve = policy.plan(policy.PAIRS, delay)
    independent.replay(solve(63), policy.PAIRS, tuple(range(6)), delay)


def test_no_learning_from_omissions():
    # The same five labeled records are compatible with two strict orders.
    # A collector promising to write them only in one case cannot change that.
    traces = [policy.replies(o, policy.PAIRS) for o in ("ABCD", "ABDC")]
    assert traces[0][:5] == traces[1][:5]
    assert traces[0][-1] != traces[1][-1]


def test_anticipation_and_recall_are_separate_channels():
    # A one-bit observer remembers any difference it is allowed to see.
    slots = [t+1 for t in challenges.TIMES]
    logs = challenges.study()["online_records"]
    def view(ids, reveal):
        return [(step, item if reveal else None) for step, item in zip(slots, ids, strict=True)]
    for ids in logs.values():
        assert view(ids, False) == view(slots, False)
    assert any(view(ids, True) != view(slots, True) for ids in logs.values())
    for a, b in product((False, True), repeat=2):
        original, retained = (False, *slots, False), (a, *slots, b)
        assert (original == retained) == (not a and not b)


def test_two_obstructions_explain_all_720_sequences():
    # Post hoc prediction, checked without assuming relabeling invariance.
    for q in permutations(policy.PAIRS):
        star = bool(set(q[0]) & set(q[1]) & set(q[2]))
        disjoint = set(q[4]).isdisjoint(q[5])
        predicted = not (star or disjoint)
        unlimited = policy.plan(q, 5)
        assert any(unlimited(63 ^ (1 << i)) is not None for i in range(6)) == predicted, q
        # A single calendar (steps 2 through 6) attains the same boundary.
        assert (policy.plan(q, 3)(0b111110) is not None) == predicted, q
