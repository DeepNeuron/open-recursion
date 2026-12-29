"""Exact checks for PARALLAX-MATH-002. Full interpolation sweep runs separately."""
import json
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path

from research.parallax.math002 import diagnostics as diag, oracle, search


PANEL = json.loads(Path(search.__file__).with_name('panel.json').read_text())


def test_complete_counts_and_extremizers():
    assert len(PANEL) == 11
    for name, item in PANEL.items():
        n = item['n']
        symmetric = name.startswith('cubic')
        count = (16*comb(n+1, 4) if symmetric else 3**10-1 if name.startswith('quadratic')
                 else (3 if name.startswith('ternary') else 2)**(2**n))
        assert item['attempted'] == count == item['eligible']+item['outside']+item['constant']
        assert item['violations'] == 0
        for level, row in item['by_degree'].items():
            a = row['values']
            den = row['denominator']
            assert max(map(abs, a)) <= den
            d, v, i = search.edges(n, a, symmetric)
            assert (d, v, i) == oracle.spectrum(n, a, symmetric)
            assert str(d) == level
            scale = (den << n)**2
            assert F(v, scale) == F(row['variance'])
            assert F(max(i), scale) == F(row['max_influence'])
            assert F(d*d*max(i)*scale, v*v) == F(row['ratio']) >= 1


def test_exact_replays():
    assert search.evaluate(3, ((x, 1) for x in product((-1, 0, 1), repeat=8))) == PANEL['ternary-3']
    assert search.evaluate(16, search.cubic_grid(16), True) == PANEL['cubic-16']


def test_chebyshev_winners():
    for n in (16, 32, 64):
        row = PANEL[f'cubic-{n}']['by_degree']['3']
        for k, v in enumerate(row['values']):
            t = F(n-2*k, n)
            assert F(v, row['denominator']) == 4*t**3-3*t


def test_sparse_tests_do_not_certify_boundedness():
    diagonal, off, row_sum, peak, accepted = diag.flat_example()
    assert diagonal == 4*off == F(1, 2)
    assert row_sum == -F(1, 8) and peak == 2 and not accepted


def test_spectral_diagnostics_and_both_signs():
    for x in product((-1, 0, 1), repeat=4):
        a = [F(t, 4) for t in oracle.walsh(x)]
        diag.verify_rank(a)
    for sign in (1, -1):
        a = [F(int(i in (1, 2, 4)) + sign*int(i == 7), 2) for i in range(8)]
        assert diag.verify_rank(a) == 1
        assert diag.psd(diag.local_matrix(a)) == (sign == -1)


def test_symmetric_evaluator_against_expanded_cube():
    for n in range(1, 6):
        for vals in product((-1, 1), repeat=n+1):
            full = [vals[x.bit_count()] for x in range(1 << n)]
            assert search.edges(n, full) == oracle.spectrum(n, vals, True)
            assert search.edges(n, vals, True) == oracle.spectrum(n, full, False)
