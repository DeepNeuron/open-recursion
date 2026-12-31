"""Cross-check the search using the whole hidden latch, including unseen bits."""
from itertools import product
import json
from pathlib import Path

import pytest

from research.hephaestus008 import renew as r, pooled, lower
from fractions import Fraction


def test_report_and_optimum():
    result = r.report()
    assert result == json.loads(Path(r.__file__).with_name('report.json').read_text())['separate_blocks']
    assert result['minimum'] == 4841
    assert result['endpoint_cases'] == 512 and result['all_frozen_cases'] == 16
    assert result['guarantee'] and .775 < result['intermittent_endorsement'] < .776
    # Independently minimize by spend. Permit purchases of the third bit,
    # which adds no information on the all-zero path at t=0.
    for fee in range(4):
        cap = 790 + 99*fee
        # Exact miss probability in units of 1 / 100^budget.
        nums = []
        for b in range(cap+1):
            opts = [100**b]
            for d, m in [(6+fee, 98), (8+fee, 97), (14+fee, 97)]:
                if d <= b:
                    opts.append(m * nums[b-d] * 100**(d-1))
            nums.append(min(opts))
        assert 20*nums[cap-1] > 100**(cap-1)
        assert 20*nums[cap] <= 100**cap


def test_full_latch_propagation():
    for mask, initial, t in product(range(32), range(8), (0, 10)):
        costs = []
        # Keep the mass of all paths yet to nominate a recipe.
        live = [int(x == initial) for x in range(8)]
        den = 1
        winner = 0
        for k, p in enumerate(r.PROGRAMS):
            works = mask & (1 << k)
            if works:
                costs.append(r.fee(p))
            for panel in r.synthesize(p)[1]:
                if works:
                    old = sum(live)
                    live = [old*n for n in r.residual(t)]
                    den *= 1000
                    winner *= 1000
                observed = 2 if len(panel) == 1 else 3
                for x in range(8):
                    if (initial ^ x) & observed and live[x]:
                        assert works, 'false credit to a stale command'
                        if r.fee(p) == min(costs):
                            winner += live[x]
                        live[x] = 0
        if mask:
            a, b = r.evaluate(mask, initial, t)
            assert (den-winner)*b == a*den
            assert 20*winner >= 19*den
        else:
            assert winner == 0 and sum(live) == den


def exercise(effective):
    run = r.session(0)
    p, panel, spent = next(run)
    while True:
        try:
            w = 3 if p == effective else 0
            p, panel, spent = run.send(r.project(w, panel))
        except StopIteration as done:
            return done.value, spent


def test_ordered_invention_and_abstention():
    assert exercise(()) == ((), 6)
    assert exercise(('flush', 'rearm')) == (('flush', 'rearm'), 790+889+988+9)
    assert exercise(('rearm', 'flush')) == (('rearm', 'flush'), 4841-1087+9)
    assert exercise(None) == (None, 4841)
    run = r.session(0)
    next(run)
    with pytest.raises(ValueError):
        run.send((None,))


def test_boundary_contamination():
    # 101 is possible even at t=0. It hides behind the single bit of
    # a refreshing final probe. A replay command can then reveal it.
    assert r.residual(0)[5] > 0
    assert r.project(5, r.ONE) == r.project(0, r.ONE)
    assert r.project(5, r.PAIR) != r.project(0, r.PAIR)
    run = r.session(0)
    assert next(run)[:2] == ((), r.ONE)
    assert run.send(r.project(5, r.ONE))[:2] == ((), r.PAIR)
    # A second matching pair restores both observed coordinates.
    for _ in range(98):
        p, panel, _ = run.send(r.project(0, r.PAIR))
    assert (p, panel) == (('flush',), r.ONE)
    assert all(r.synthesize(p)[1][-1] == r.PAIR for p in r.PROGRAMS)


def test_pooled_report_and_tail():
    result = pooled.report()
    assert result == json.loads(Path(r.__file__).with_name('report.json').read_text())
    assert result['pooled_budget'] == 3271
    assert result['meets_target'] and not result['false_credits']
    assert result['surviving_cheaper_tails'] == [0, 0]
    assert .66 < result['intermittent_idle_endorsement'] < .67
    # Positive control for the necessary-condition search. Grant five
    # slots rather than four, so it must admit the winning suffix.
    assert lower.survives((1, 1, 2, 3, 4), (1, 0, 1, 1, 1), False)


def forward(mask, initial, t):
    # Propagate all eight latch states forward. Zero-weight prefixes are
    # ignored. Use exact rationals even when paths have different lengths.
    graph, root = pooled.build(initial & 3)
    live = [[0]*8 for _ in graph]
    live[root][initial] = Fraction(1)
    wins = total = 0
    best = min([r.fee(p) for i, p in enumerate(r.PROGRAMS) if mask & (1 << i)],
               default=None)
    for k in reversed(range(len(graph))):
        if not any(live[k]):
            continue
        kind, arg, zero, one = graph[k]
        weights = live[k]
        if kind == 'end':
            amount = sum(weights)
            total += amount
            if arg is not None:
                assert mask & (1 << arg)
                if r.fee(r.PROGRAMS[arg]) == best:
                    wins += amount
            elif not mask:
                wins += amount
        elif kind == 'run':
            if mask & (1 << arg):
                unit = sum(weights) / 1000
                weights = [unit * n for n in r.residual(t)]
            for i, m in enumerate(weights):
                live[zero][i] += m
        else:
            for i, m in enumerate(weights):
                live[one if r.project(i, (arg,))[0] else zero][i] += m
    assert total == 1
    return wins


def test_forward_endpoint_worlds():
    for mask, pair in product(range(32), range(4)):
        cost, expected, wrong = pooled.evaluate(pair, mask)
        assert wrong == 0 and cost <= 3271 and expected >= Fraction(19, 20)
        for initial, t in product((pair, pair+4), (0, 10)):
            assert forward(mask, initial, t) == expected


def test_pooled_session_does_not_reward_a_pool():
    # First pool changes on the ordered pair. Only a later isolated
    # transition can earn credit. Check both directions of composition.
    for target in (None, (), ('flush', 'rearm'), ('rearm', 'flush')):
        run = pooled.session(0)
        word = 0
        item = next(run)
        try:
            while True:
                kind, arg, spent = item
                if kind == 'run':
                    if arg == target:
                        word ^= 3
                    item = run.send(None)
                else:
                    item = run.send(r.project(word, (arg,))[0])
        except StopIteration as end:
            assert end.value == target
            if target is None:
                assert spent == 3271
    run = pooled.session(0)
    next(run)
    with pytest.raises(ValueError):
        run.send(1)
