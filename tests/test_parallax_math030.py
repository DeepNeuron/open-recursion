"""Independent finite checks of the environmental and averaging arguments."""
from collections import Counter
from fractions import Fraction as Q
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
from math import comb, prod
from pathlib import Path
import pytest

root = Path(__file__).resolve().parents[1]/'research/parallax/math030'
spec = spec_from_file_location('environmental', root/'audit.py')
m = module_from_spec(spec)
spec.loader.exec_module(m)


def test_exact_certificate():
    m.run()


def test_orbit_sums_by_literal_flag_subsets(monkeypatch):
    # Keep eleven marked sites and three unmarked blocks. Check every one of
    # the 512 environments, distinguishing repeated from distinct blocks.
    monkeypatch.setattr(m, 'N', 14)
    for flags in product([-1, 1], repeat=9):
        counts = Counter(flags[3*i:3*i+3].count(-1) for i in range(3))
        terms = {(0, 0): 1}
        for d in range(1, 4):
            for ix in combinations(range(9), d):
                key = d, len({i//3 for i in ix})
                terms[key] = terms.get(key, 0)+prod(flags[i] for i in ix)
        actual = tuple(terms[k] for k in sorted(terms))
        for k, length in ((0, 7), (2, 7), (3, 4), (6, 4), (7, 2), (10, 2), (11, 1)):
            a = (11-k, k, 0, 0)
            n = tuple(r+counts[i] for i, r in enumerate(a))
            assert m.environment(a, n) == actual[:length]


def test_merged_sign_count_by_enumeration():
    # Flip type 1 AFTER conditioning on the common pre-flip sum.
    types = (0, 1, 1, 2, 2, 2, 3)
    bins = ((0, 1), (2, 3))
    for a in product(range(2), range(3), range(4), range(2)):
        chosen = [list(combinations([i for i, t in enumerate(types) if t == k], r))
                  for k, r in enumerate(a)]
        supports = [sum(parts, ()) for parts in product(*chosen)]
        total, number = Counter(), Counter()
        for signs in product((-1, 1), repeat=7):
            key = sum(signs[:3]), sum(signs[3:])
            y = [s*(-1 if k == 1 else 1) for s, k in zip(signs, types)]
            total[key] += sum(prod(y[i] for i in S) for S in supports)
            number[key] += 1
        for key, count in number.items():
            expected = (-1)**a[1]*len(supports)
            for g, n, x in zip(bins, (3, 4), key):
                b = sum(a[i] for i in g)
                expected *= Q(m.char(n, x, b), comb(n, b))
            assert expected == Q(total[key], count)


def test_mutated_rule_and_population():
    rows = list(m.rows())
    heavy = max(rows, key=lambda r: abs(r[0]))
    heavy[0] *= -1  # identical weight cost
    with pytest.raises(AssertionError):
        m.verify(rows)
    heavy[1][0] += 1
    with pytest.raises(AssertionError):
        m.evaluate(heavy[1:])


def test_conditioning_is_not_sampling_with_replacement():
    # The sum-zero slice has negative two-site correlation.
    assert Q(m.char(4, 0, 2), comb(4, 2)) == Q(-1, 3)
    assert (Q(0, 4))**2 == 0
    assert len(m.LOW) == 419 and len(m.HIGH) == 144
    assert sum(m.target(a) for a in m.profiles(11)) == Q(comb(441, 11), 1024)*sum(
        Q(comb(33, k), 2**33) for k in range(3, 15))
