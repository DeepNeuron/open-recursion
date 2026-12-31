"""Independent exhaustive full-shot trees and residual-stream checks."""
from itertools import product
from pathlib import Path
import json

import pytest

from research.hephaestus006 import realize
from research.hephaestus007 import certify as c


def kernels():
    # Forget the policy DP. Iterate all next-wire and completion decisions,
    # then run each tree on eight words. Count non-alarm mass by spend.
    prices = (6, 2, 2)
    for i in range(3):
        children = [None] + [(j, p, q) for j in range(3) if i != j
                             for p, q in product((False, True), repeat=2)]
        for branches in product(children, repeat=2):
            mass = [0]*8
            for word, weight in enumerate([969, 1, 1, 9, 1, 9, 9, 1]):
                cost = 4 + prices[i]
                branch = branches[(word >> i) & 1]
                if branch:
                    cost += prices[branch[0]]
                    if branch[1 + ((word >> branch[0]) & 1)]:
                        cost = 14
                        if word.bit_count() % 2:
                            continue
                mass[cost//2] += weight
            yield tuple(mass)


def test_all_orders_and_first_passing_budget():
    trees = list(kernels())
    assert len(trees) == 243
    # Independent lower and upper envelopes, rounding outwards each shot.
    # Even accumulated rounding uncertainty cannot change either decision.
    scale = 10**12
    lower, upper = [scale]*7, [scale]*7
    rows = [[(k, m) for k, m in enumerate(row) if m] for row in set(trees)]
    for b in range(7, 4073):
        for seq, rounding in ((lower, 0), (upper, 999)):
            least = min(sum(m*seq[b-k] for k, m in row) for row in rows)
            seq.append((least + rounding)//1000)
    assert min(lower[:-1])*20 > scale >= upper[-1]*20
    exact, plans = c.optimize()
    assert len(plans) == len(lower)
    for k, x in enumerate(exact):
        unit = 1000**(k//3)
        assert lower[k]*unit <= x*scale <= upper[k]*unit


def test_replay_and_drift():
    result = c.report()
    assert result == json.loads(Path(c.__file__).with_name('report.json').read_text())
    assert result['minimum_price'] == 8144
    assert result['repeated_pass'] == .996 and result['shifted_pass'] > .36
    assert result['safe_pass'] == 1
    for hit, name, n in [(1, 'triple_only', 2995), (4, 'full_parity', 748)]:
        assert result[name] == dict(price=14*n, shots=n)
        assert 20*(1000-hit)**n <= 1000**n
        assert 20*(1000-hit)**(n-1) > 1000**(n-1)


def test_stream_controller():
    for word in range(8):
        stream = c.session()
        number, site, left = next(stream)
        assert (number, site, left) == (1, 8, 8138)
        while True:
            try:
                nxt, wire, remaining = stream.send((word >> (9, 8, 3).index(site)) & 1)
            except StopIteration as stop:
                assert stop.value == ('withhold' if word.bit_count() % 2 else 'rate_pass')
                break
            assert nxt in (number, number+1)
            assert 0 <= remaining < left
            assert left-remaining == (4 if nxt > number else 0) + (6 if wire == 3 else 2)
            number, site, left = nxt, wire, remaining
    stream = c.session()
    next(stream)
    with pytest.raises(ValueError):
        stream.send(None)


def test_model_link_and_unknown_support():
    menu = json.loads(Path(realize.__file__).with_name('menus.json').read_text())['pairwise']
    assert menu['fanouts'][2] == [3, 8, 9, {'exact_pairs': [100, 2, 2, 2, 1, 1, 1]}]
    assert realize.decide(menu)['verdict'] == 'undetermined'
    assert realize.support({'sample_joint': [1000000]+[0]*7}) == 'unknown'
    for t in range(11):
        law = c.observation(t)
        assert [sum(v for i, v in enumerate(law) if i & m == m)
                for m in (0, 1, 2, 4, 3, 5, 6)] == [1000, 20, 20, 20, 10, 10, 10]
        assert sum(law[i] for i in [1, 2, 4, 7]) == 4*t
