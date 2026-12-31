"""Exploratory only. An adaptive controller changes q after every mismatch."""
from collections import defaultdict
from fractions import Fraction as F

from research.hephaestus009.drift import average_lower


def test_average_lower():
    assert average_lower(8, 256, 112) == 3949
    assert average_lower(2, 340, 0) == 0
    assert average_lower(2, 340, 340) is None


def test_first_crossing():
    # d=4, q_i is 1/4 or 3/4 according to the parity of previous hits.
    paths = {(0, 0): F(1)}
    error = 0
    for n in range(1, 65):
        nxt = defaultdict(F)
        bounds = [average_lower(4, n, k) for k in range(n+1)]
        for (k, past), mass in paths.items():
            q = 1 + 2*(k % 2)
            hit = F(3*q, 16)
            for j, probability in ((k, 1-hit), (k+1, hit)):
                if bounds[j] is None or bounds[j]*n > (past+q)*2500:
                    error += mass*probability
                else:
                    nxt[j, past+q] += mass*probability
        paths = nxt
    assert sum(paths.values()) + error == 1
    assert 0 < error <= F(1, 100)
