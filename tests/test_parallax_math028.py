"""Independent attacks on the phase-only degree-80 relaxation."""
from fractions import Fraction as Q
from importlib.util import module_from_spec, spec_from_file_location
from math import comb, prod
from pathlib import Path
import json
import pytest

root = Path(__file__).resolve().parents[1]/'research/parallax/math028'
spec = spec_from_file_location('multiplicity', root/'audit.py')
m = module_from_spec(spec)
spec.loader.exec_module(m)


def test_obstruction():
    rows = json.loads((root/'nodes.json').read_text())
    costs = m.bounds(rows)
    assert m.threshold()-sum(costs.values()) > Q(43, 1000)
    with pytest.raises(AssertionError):
        m.bounds(rows[:-1]+rows[:1])
    rows[0][2][0][0] += 1
    with pytest.raises(AssertionError):
        m.bounds(rows)


def test_tied_phases_lose_information():
    z = 1j
    # Identical positive-frequency phase, distinct one-negative terms.
    assert z*z == z**2
    assert 12*z**2+z.conjugate()**2 == -13
    assert 11*z**2+2*z*z.conjugate() == -9


def test_relaxation():
    levels = m.logical()
    peak = m.relaxation(levels)
    # Independently maximize the product of counts by dynamic programming.
    best = [1]+[0]*441
    for r in m.PROFILE:
        best = [max(best[n-h]*comb(h, r) for h in range(n+1)) for n in range(442)]
    mass = prod(comb(n, r) for n, r in zip((80, 201, 120, 40), m.PROFILE))
    assert best[-1] == mass and peak < 1
    assert abs(levels[11]/1024) > 8*m.cost(next(
        row for row in json.loads((root/'nodes.json').read_text())
        if tuple(row[0]) == m.PROFILE))
    # The all-positive, all-cubic state leaves only the linear term.
    assert levels[1] > 9
    p, d = m.previous.routing(3)
    assert levels[11] == Q(m.FALL * sum(c*11**k for (i, j, k), c in p.items()
                                      if i+j == 11), 2**11*d)
