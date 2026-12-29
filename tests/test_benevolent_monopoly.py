"""Counterfactuals for SOVEREIGN IV. All people and capacities are fictitious."""
import json
from pathlib import Path

import pytest

from research.parallax.benevolent_monopoly import ledger as m


def test_registered_grid():
    assert m.replay() == json.loads(Path(m.__file__).with_name("counts.json").read_text())


def test_equal_service_equal_spend_different_exit():
    assert m.simulate(3, [0, 0, 0], 1, 1) == (9, 3)
    assert m.simulate(3, [1, 1, 1], 1, 1) == (9, 0)
    # A provider-controlled renewal turns the three nominal exits into zero.
    _, unfinished = m.simulate(3, [1, 1, 1], 1, 1)
    revoked = 3
    assert m.solve(unfinished, [0], 0) == (0, 0)
    assert m.solve(unfinished+revoked, m.all_costs(3, 0, 0, 1), 0) is None


def test_overshooting_minimum_and_tie_break():
    costs = m.all_costs(3, 5, 1, 1)
    assert costs == [15, 12, 10, 9]
    assert m.solve(3, costs, 2) == (9, 3)
    tied = m.all_costs(3, 3, 1, 1)
    assert tied == [9, 8, 8, 9]
    assert m.solve(3, tied, 2) == (8, 1)
    # With expensive builds, stop as soon as the handoff is feasible.
    assert m.solve(3, m.all_costs(3, 5, 1, 5), 2) == (16, 1)


def test_one_at_a_time_and_common_veto():
    assert m.solve(1, [0, None], 1) == (0, 0)
    assert m.solve(2, [0, None, None], 1) is None
    # Two providers each offering two seats. Count by independent controller.
    def guaranteed(owners):
        return min(sum(2 for other in owners if other != lost) for lost in owners)
    costs = m.all_costs(2, 1, 0, 1)
    assert m.solve(2, costs, guaranteed(["P", "Q"])) == (2, 0)
    assert m.solve(2, costs, guaranteed(["P", "P"])) is None


def test_early_departure_unfunded_and_protected_reserve():
    assert m.solve(3, m.all_costs(3, 2, 1, 1), 0) is None
    cost, need = m.solve(3, m.all_costs(3, 3, 1, 1), 0)
    assert (cost, need) == (9, 3)
    # Gross stock 10, two units reserved elsewhere. A pledge is not cash.
    assert 10 - 2 < cost <= 10
    assert m.solve(0, m.all_costs(0, 0, 0, 0), 0) == (0, 0)
    with pytest.raises(ValueError):
        m.simulate(1, [1, 1], 1, 0)


def test_post_registration_exit_dates():
    # Compare the all-dates bound to explicit service and withdrawal on
    # every prefix of every schedule. Include adequate terminal coverage
    # with inadequate earlier coverage.
    from itertools import product

    for n, h, c in product(range(4), range(4), range(3)):
        plans = [xs for xs in product(range(c+1), repeat=h) if sum(xs) <= n]
        for fallback in product(range(n+1), repeat=h+1):
            best = {}
            for xs in plans:
                if all(m.simulate(n, xs[:t], c, 1)[1] <= s for t, s in enumerate(fallback)):
                    q = sum(xs)
                    spend, _ = m.simulate(n, xs, c, 1)
                    best[q] = min(best.get(q, spend), spend)
            expected = {
                q: q + sum(n-min(q, c*t) for t in range(h))
                for q in range(min(n, c*h)+1)
                if all(n <= min(q, c*t)+s for t, s in enumerate(fallback))
            }
            assert best == expected
