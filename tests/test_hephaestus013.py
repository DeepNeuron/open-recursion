"""Cross-check full policy enumeration with cellwise backward induction."""
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

import pytest
from research.hephaestus013 import worth as w


def backward(theta, price, routes=False):
    # Map a physical state to utilities in ticks. No shared menu or score code.
    def rewards(x):
        high = x.bit_count() % 2
        exits = (-16*high, -16*(1-high)) if routes else (0,)
        return (theta*8-price+32*high-16, *exits)

    def stop(xs):
        return max(map(sum, zip(*(rewards(x) for x in xs))))

    def value(xs, available):
        # Free choice of action after a cell is known.
        return max([stop(xs)] + [split(xs, available, i) for i in available])

    def split(xs, available, i):
        return sum(value([x for x in xs if (x >> i) % 2 == b], available-{i})
                   for b in (0, 1))-len(xs)

    worlds = range(4)
    raw = max(split(worlds, {0, 1}, i) for i in (0, 1))
    # Every unordered bipartition once, fixing world 0 on the first side.
    composite = max(stop([0]+[i+1 for i in range(3) if bits[i]]) +
                    stop([i+1 for i in range(3) if not bits[i]])-8
                    for bits in product((0, 1), repeat=3) if not all(bits))
    base = stop(worlds)
    full = sum(max(rewards(x)) for x in worlds)
    return F(base, 32), F(full-base, 32), F(max(raw, composite)-base, 32)


def test_replay():
    path = Path(w.__file__).with_name('report.json')
    assert path.read_text() == json.dumps(w.report(), indent=2, default=str)+'\n'


@pytest.mark.parametrize("routes", [False, True])
def test_bellman(routes):
    menu = list(w.menu(w.ROUTES if routes else w.ACTIONS))
    assert len({p.name for p in menu}) == len(menu) == (354 if routes else 102)
    for d in range(65):
        for v, row in w.evaluate(d, routes=routes)['valuations'].items():
            assert (row['baseline'], row['free'], row['net']) == backward(v, d, routes)


def test_policy_boundaries():
    for d in range(65):
        row = w.evaluate(d)
        expected = (['keep'] if d <= 12 else ['switch'] if d >= 52 else
                    ['q6:switch/keep', 'raw0:switch/keep|keep/switch',
                     'raw1:switch/keep|keep/switch'] if 28 <= d <= 36 else [])
        assert row['common'] == expected
        assert row['statewise'] == (['keep'] if d <= 8 else ['switch'] if d >= 56 else [])
        for v, info in row['valuations'].items():
            assert info['free'] == max(0, F(16-abs(8*v-d), 16))
    assert w.evaluate(52)['valuations'][5]['net'] == 0
    assert w.evaluate(54)['valuations'][5]['free'] == F(1, 8)
    assert w.evaluate(54)['valuations'][5]['net'] == -F(1, 8)
    assert max(r[w.KEEP] for r in w.rewards(5, 56)) == 0
    assert all(r[w.KEEP] < 0 for r in w.rewards(5, 57))


def test_conditional_complementarity():
    for v in w.infer(w.HISTORY):
        rows = w.rewards(v, 32)
        base = max(sum(x[a] for x in rows) for a in w.ACTIONS)
        for i in (0, 1):
            gross = sum(max(sum(x[a] for j, x in enumerate(rows) if (j >> i) & 1 == bit)
                            for a in w.ACTIONS) for bit in (0, 1))
            assert gross == base
        assert sum(max(x.values()) for x in rows)-8 > base


def test_return_and_ambiguity():
    assert w.evaluate(64)['common'] == ['switch']
    returned = w.evaluate(64, routes=True)
    assert returned['common'][0] == 'q6:route0/route1'
    assert all(v['net'] == F(3, 4) for v in returned['valuations'].values())
    assert w.evaluate(44)['common'] == []
    assert w.evaluate(44)['valuations'][3]['net'] < 0
    assert w.evaluate(44)['valuations'][5]['net'] > 0
    assert w.evaluate(44)['valuations'][4]['net'] == 0


def test_exploratory_comparison():
    ambiguous = 0
    for d in range(65):
        choices = w.clarify(d)
        if w.evaluate(d)['common']:
            assert not choices
        else:
            ambiguous += 1
            assert choices
            for query in choices:
                for v in (3, 4, 5):
                    answer = w.KEEP if v > query['price'] else w.SWITCH
                    assert set(query['branches'][answer]) <= set(w.evaluate(d)['valuations'][v]['optimal'])
    assert ambiguous == 30
    assert [q['price'] for q in w.clarify(44)] == [F(7, 2), F(9, 2)]


def test_hard_limit_is_not_inferred():
    # Two rules fit the historical choices, then disagree at a high residual.
    compensable = lambda d, shock: 5+shock > d
    veto = lambda d, shock: d < 6 and compensable(d, shock)
    for d, action in w.HISTORY:
        assert compensable(d, 0) == veto(d, 0) == (action == w.KEEP)
    assert compensable(F(25, 4), 2) and not veto(F(25, 4), 2)


def test_failed_model_and_drift():
    assert w.infer(w.HISTORY) == [3, 4, 5]
    assert w.evaluate(64, history=())['statewise'] == []
    assert w.evaluate(64, history=((6, 'keep'), (8, 'switch')))['common'][0] == 'q6:switch/keep'
    with pytest.raises(ValueError):
        w.infer(((2, 'switch'), (6, 'keep')))
    with pytest.raises(ValueError):
        w.infer(((2, 'defer'),))
