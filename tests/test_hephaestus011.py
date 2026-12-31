"""Forward probability flow, independently of the backward policy evaluator."""
import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path

import pytest
from research.hephaestus011 import selection as s


def forward(rule, p, q, cost, horizon):
    # Independent basis order: (answer, location, memory).
    dist = {(b, j, 0): 1 for b, j in product(range(2), repeat=2)}
    income = 0
    scale = 4
    for t in range(horizon):
        after = {}
        for (b, j, m), mass in dist.items():
            port, pred, tx = rule[m]
            if port is None:
                guessed, sent = pred[0], tx[b]
            else:
                hit = j == port and b == 1
                guessed, sent = pred[int(hit)], tx[2 if hit else b]
            income += mass * ((16 if guessed == b else 8) - (0 if port is None else cost))
            if t+1 < horizon:
                for db, dj in product(range(2), repeat=2):
                    key = (b ^ db, j ^ dj, sent)
                    after[key] = after.get(key, 0) + mass*(20-q if db else q)*(20-p if dj else p)
        if t+1 < horizon:
            dist = after
            income *= 400
            scale *= 400
            assert sum(dist.values()) == scale
    return income, scale


@pytest.fixture(scope="module")
def data():
    return s.report()


def test_replay(data):
    assert json.dumps(data, indent=2)+'\n' == Path(s.__file__).with_name('report.json').read_text()
    assert len(set(s.RULES)) == 5184
    assert sum(map(s.no_feedback, s.RULES)) == (4 + 2*4*4)**2


@pytest.mark.parametrize("key", list(s.CASES))
def test_every_value(key, data):
    args = s.CASES[key]
    trans = s.transitions(*args[:2])
    values = []
    for rule in s.RULES:
        v, d = forward(rule, *args, 8)
        assert v == s.total(rule, trans, args[2], 8)
        values.append(v)
    row = data['cases'][key]
    assert row['winner_indices'] == [i for i, v in enumerate(values) if v == max(values)]
    assert F(row['best']) == F(max(values), d)
    assert F(row['no_message']) == max(F(v, d) for r, v in zip(s.RULES, values)
                                       if r[0] == r[1])


def test_cases(data):
    cases = data['cases']
    def winners(key):
        return {s.RULES[i] for i in cases[key]['winner_indices']}

    assert winners('primary') == {s.track(), s.track(1)}
    assert winners('alternating') == {s.track(0, True), s.track(1, True)}
    assert F(cases['primary']['best']) == F(8784836, 78125)
    assert F(cases['primary']['no_feedback']) == F(8450276, 78125)
    assert cases['no_location']['best'] == cases['no_location']['no_message'] == '104'
    assert cases['expensive']['best'] == cases['expensive']['no_probe'] == '96'
    assert cases['stable_answer']['best'] == cases['stable_answer']['copy_answer'] == '606/5'
    for rule in winners('stable_answer'):
        for j, b, m in product(range(2), repeat=3):
            _, s1 = rule[m].play(j, b)
            assert rule[s1].port is None
            assert rule[s1].prediction == (b,)


def test_incoming_bit_selects_query():
    for m, j, b in product(range(2), repeat=3):
        row = s.track()[m]
        assert row.port == m
        assert row.play(j, b) == (int(m == j and b), j if b else m)


def test_selection(data):
    r = data['cases']['primary']
    pay = [s.total(rule, s.transitions(18, 10), 1, 8) for rule in s.RULES]
    freq = [F(1, len(pay))]*len(pay)
    for t in range(3):
        assert sum(freq) == 1
        winners = sum(freq[i] for i in r['winner_indices'])
        assert winners == s.share(pay, r['winner_indices'], t)
        weight = [v*f for v, f in zip(pay, freq)]
        denom = sum(weight)
        freq = [w/denom for w in weight]
    assert 0.57 < r['best_share']['100'] < 0.58
    assert r['best_share']['500'] > 0.998


def test_one_generation_has_no_carry():
    r = s.evaluate(18, 10, 1, horizon=1)
    assert r['best'] == r['no_message'] == '13'


@pytest.mark.parametrize("args", [(21, 10, 1), (18, -1, 1), (18, 10, 8), (18, 10, 1, 0)])
def test_invalid(args):
    with pytest.raises(ValueError):
        s.evaluate(*args)
