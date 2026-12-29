from fractions import Fraction as Q
from math import comb
from pathlib import Path
import json

from research.parallax.math018 import audit


def test_panel():
    assert audit.audit() == json.loads(Path(audit.__file__).with_name('panel.json').read_text())


def test_generating_function():
    for n in range(2, 18):
        for j in range(n+1):
            direct = [sum((-1)**s * comb(j, s)*comb(n-j, k-s)
                          for s in range(k+1)) for k in range(n+1)]
            assert audit.levels(n, j, n) == direct


def test_direct_mixed_orders():
    for n in (6, 7):
        audit.direct(n, 6, 3)


def test_equal_leakage_opposite_reachability():
    # Only the signs on the complement differ. All signals are scaled
    # by a common factor, which cancels in the reported ratio.
    for outside in (1, 3, 6):
        for route in (False, True):
            x = [9999 if not (i & 1) else (1 if not route else
                 sum((-1)**(i >> j & 1) for j in range(1, outside+1)))
                 for i in range(2 << outside)]
            scale = outside if route else 1
            tail = sum(z*z for z in x[1::2])
            assert Q(tail, sum(z*z for z in x[::2])) == Q(scale, 9999**2)
            # Rescaling the tail by sqrt(9999/scale) gives exactly
            # 1/10000 of total squared energy for either routing.
            assert Q(tail*9999, scale*sum(z*z for z in x[::2])+tail*9999) == Q(1, 10000)
            for j in range(1, outside+1):
                assert any(z != x[i ^ (1 << j)] for i, z in enumerate(x)) == route


def test_adaptive_prediction_against_every_next_query():
    from functools import lru_cache
    from math import comb
    # Every restriction and every remaining query, no symmetry reduction.
    for n, d in ((4, 4), (6, 4), (6, 6)):
        values = [sum((-1)**((s & x).bit_count()) * 2**(d-1-s.bit_count())
                      for s in range(1 << n) if s.bit_count() < d and s.bit_count() % 2)
                  for x in range(1 << n)]

        @lru_cache(None)
        def best(known, ones, k):
            if not k:
                cell = [v for x, v in enumerate(values) if x & known == ones]
                return Q(sum(cell), len(cell))**2
            choices = []
            for j in range(n):
                bit = 1 << j
                if not known & bit:
                    choices.append((best(known | bit, ones, k-1)
                                    + best(known | bit, ones | bit, k-1))/2)
            assert min(choices) == max(choices)
            return max(choices)

        for k in range(n+1):
            answer = best(0, 0, k)
            exact = sum(comb(k, j)*4**(d-1-j) for j in range(1, d, 2))
            assert answer == exact
            assert n*answer <= k*best(0, 0, n)
