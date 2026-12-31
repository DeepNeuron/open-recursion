"""Independent checks for the design space, library bound and transfer split."""
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
import json

import pytest
from research.hephaestus012 import generate as g


@pytest.fixture(scope="module")
def report():
    return g.report()


def test_replay(report):
    assert json.dumps(report, indent=2)+'\n' == Path(g.__file__).with_name('report.json').read_text()


def test_truth_table_semantics():
    # A second implementation applies each gate to all sixteen rows in parallel.
    mask = 65535
    for recipe in g.RECIPES:
        for task in range(1, 16):
            init, same, change = recipe
            state = mask*init
            for wire, column in zip(g.WIRES, [43690, 52428, 61680, 65280]):
                gate = change if wire & task else same
                result = 0
                for idx in range(4):
                    if gate & (1 << idx):
                        result |= (state if idx & 2 else ~state) & (column if idx & 1 else ~column)
                state = result & mask
            read = g.construct(recipe, g.calibration(g.target(task)))
            assert read == g.partition(state)


def test_selection_and_transfer(report):
    r = report['selection']
    assert len(g.RECIPES) == len(set(g.RECIPES)) == 512
    assert {tuple(w['recipe']) for w in r['winners']} == set(product((0, 1), (3, 12), (6, 9)))
    assert (r['best'], r['runner_up'], r['fixed']) == ('30', '27', '29')
    assert all(w['novel'] == 5 and w['hits'] == (16,)*5 for w in r['winners'])
    assert sorted(g.WIRES+g.PAIRS+g.RESERVED) == list(range(1, 16))
    assert len({g.partition(g.target(m)) for m in range(1, 16)}) == 15
    for w in r['winners']:
        for task in g.RESERVED:
            table = g.target(task)
            assert g.construct(w['recipe'], g.calibration(table ^ 65535)) == table ^ 65535


def test_library_dual(report):
    # Assign k signed tasks to a single question. For each input choose
    # its bit freely to agree with the majority. Includes arbitrary nonlinear sensors.
    targets = [[(-1)**((m & x).bit_count()) for m in g.PAIRS] for x in range(16)]
    envelope = [0]*7
    for signs in product((-1, 0, 1), repeat=6):
        k = sum(map(abs, signs))
        gain = sum(abs(sum(s*y for s, y in zip(signs, row))) for row in targets)
        envelope[k] = max(envelope[k], gain)
    assert envelope == [0, 16, 16, 24, 32, 32, 32]
    upper = 48 + max(a+b for a, b in zip(envelope, reversed(envelope)))//2
    lib = report['library']
    assert lib['pair_total'] == upper == 72
    assert lib['single'] == 48+envelope[-1]//2 == 64
    assert lib['partitions'] == 32768 and lib['optimal_unordered_pairs'] == 6136
    assert comb(lib['partitions']+1, 2) == 536887296
    assert sum(map(max, *map(g.profile, lib['example']))) == upper
    assert all(g.profile(g.target(m)) == (8,)*6 for m in g.WIRES)


def test_threshold_and_controls(report):
    assert report['selection']['break_even'] == '1/2'
    for rate in (F(0), F(1, 2), F(3, 4), F(1)):
        assert g.fitness(64, 96, rate, 2) - g.fitness(64, 72, rate, 0) == 4*rate-2
    ctrl = report['controls']
    assert ctrl['stable'] == ctrl['saturated'] == ['30', '32']
    assert ctrl['fee_seven'] == ['25', '29']
    a, b = ctrl['indistinguishable']
    assert g.calibration(a) == g.calibration(b)
    assert ctrl['shifted_hits'] == 5
    for w in report['selection']['winners']:
        assert g.hits(g.construct(w['recipe'], g.calibration(b)), b) == 5


def test_response_to_selection(report):
    shares = report['selection']['shares']
    assert shares[0] == {'constructors': 0.5, 'top_recipes': 1/128}
    assert shares[10]['constructors'] < 0.10
    assert shares[500]['top_recipes'] > 0.99999
    for t, row in shares.items():
        # Unnormalized odds of all eight winning recipes vs fixed class.
        odds = F(1, 64)*F(30, 29)**t
        assert row['top_recipes'] == pytest.approx(float(odds)*(1-row['constructors']))


def test_coupled_outcomes_and_priority(report):
    # Both potential losses are available. Only priority changes.
    a, b = map(g.target, (3, 5))
    assert g.bit(a, 2) != g.bit(b, 2)
    assert g.hits(a, b) == 8
    for w in report['selection']['winners']:
        assert [g.construct(w['recipe'], g.calibration(t)) for t in (a, b)] == [a, b]


@pytest.mark.parametrize('cue', [(0, 1), (1, 0, 0, 0, 2), (True, 1, 0, 1, 1)])
def test_bad_cue(cue):
    with pytest.raises(ValueError):
        g.construct((0, 12, 6), cue)
