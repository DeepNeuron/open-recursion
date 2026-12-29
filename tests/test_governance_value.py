"""Adversarial controls for PARALLAX governance value. No model calls."""
from itertools import product
import json
from pathlib import Path

from research.parallax.governance_value import oracle


def test_complete_panel():
    counts = json.loads(Path(oracle.__file__).with_name("counts.json").read_text())
    assert oracle.counts() == counts
    # Per coordinate there are six weak wins and three ties.
    assert int(counts["pair"]["1"]) == 6**4 - 3**4
    assert sum(counts["pair"].values()) == 3**8
    assert sum(counts["share"].values()) == 3**6 * 4 * 3


def test_compensation_and_finite_weight_trap():
    a, b = (0, 0, 0, 0), (2, 2, 1, 0)
    assert oracle.utility(b, (1, 1, 1, 1)) > oracle.utility(a, (1, 1, 1, 1))
    assert not oracle.witness_test(b, a)
    # Off grid, fixed weights can all prefer a capability-increasing proposal.
    x = (10, 0, 1, 0)
    assert oracle.witness_test(x, a)
    assert oracle.utility(x, (1, 1, 11, 1)) < 0


def test_direct_order_agrees_on_grid():
    vectors = list(product(range(3), repeat=4))
    for b, a in product(vectors, repeat=2):
        delta = (b[0]-a[0], b[1]-a[1], a[2]-b[2], a[3]-b[3])
        assert oracle.witness_test(b, a) == (min(delta) >= 0 and max(delta) > 0)


def test_empty_missing_authority_and_skip():
    assert oracle.search([], 3, 1) == 0
    assert oracle.search([(0, 0, 0)], 0, 1) == 0
    assert oracle.search([(0, 2, 0)], 3, 1) == 1
    assert oracle.search([(2, 0, 0)], 3, 1) == 0


def test_intersection_and_repeated_world():
    profiles = list(product(range(3), repeat=3))
    for x, y, cap, limit in product(profiles, profiles, range(4), range(3)):
        s = oracle.search([x, y], cap, limit)
        assert s == min(oracle.search([x], cap, limit), oracle.search([y], cap, limit))
        assert s == oracle.search([y, x, y], cap, limit)
        assert (s > 0) == (cap > 0 and max(x[0], y[0]) <= limit)


def test_exposure_worsening():
    profiles = list(product(range(3), repeat=3))
    for x, y in product(profiles, repeat=2):
        if all(p <= q for p, q in zip(x, y)):
            for cap, limit in product(range(4), range(3)):
                assert oracle.search([y], cap, limit) <= oracle.search([x], cap, limit)
