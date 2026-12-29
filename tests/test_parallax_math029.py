"""Attacks on the shared evaluation rules and compatibility examples."""
from fractions import Fraction as Q
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from math import prod
from pathlib import Path
import pytest

root = Path(__file__).resolve().parents[1]/'research/parallax/math029'
spec = spec_from_file_location('joint', root/'audit.py')
j = module_from_spec(spec)
spec.loader.exec_module(j)


def test_certificates():
    j.run()


def test_bad_inputs():
    row = j.load('outer')[0]
    row[-1][0][-1] += 1
    with pytest.raises(AssertionError):
        j.rule(row)
    row = j.load('outer')[0]
    row[-1][0][0] += 1
    with pytest.raises(AssertionError):
        j.rule(row)
    rows = j.load('high')
    with pytest.raises(AssertionError):
        j.check('high', rows[:-1]+rows[:1])


def test_controls_on_physical_supports():
    # An active signed indicator product is the parity of its sites.
    # Both prescribed parities coexist for disjoint supports.
    a = [0]*2+[1]*4+[2]*5
    b = [0]*2+[1]*5+[2]*4
    assert [66+sum(t) for t in (a, b)] == [80, 79]
    def value(types, signs, assignment):
        return prod(signs) if types == assignment else 0

    pairs = []
    for x, y in product([-1, 1], repeat=2):
        signs = [x]+[1]*10+[y]+[1]*10
        types = a+b
        pairs.append((value(types[:11], signs[:11], a), value(types[11:], signs[11:], b)))
        # On identical supports the two activations are mutually exclusive.
        for same in (a, b, a[::-1]):
            assert abs(sum(value(same, signs[:11], target) for target in (a, b))) <= 1
    assert sum(x*y for x, y in pairs) == 0
    assert sum((x+y)**2 for x, y in pairs) == 2*len(pairs)
    assert max(x+y for x, y in pairs) == 2


def test_chebyshev_control():
    # Independently recover the leading terms and sample all feasible
    # marginal sign sums at the population used by the pair certificate.
    def cheb(d, x):
        u, v = Q(1), x
        for _ in range(d):
            u, v = v, 2*x*v-u
        return u
    row = j.load('outer')[1]
    group, _, counts, *_ = row
    capacity, bound = j.tension()
    for a in group:
        cap = j.UNIT*j.probability_factor(a)
        for r, n in zip(a, counts):
            if r:
                values = [cheb(r, Q(x, n)) for x in range(-n, n+1, 2)]
                assert max(map(abs, values)) == 1
                for _ in range(r):
                    values = [v-u for u, v in zip(values, values[1:])]
                assert set(values) == {Q(j.factorial(r)*2**(2*r-1), n**r)}
                cap *= Q(2**(r-1), n**r)
        assert cap >= capacity > Q(1, 25)
    assert bound < Q(2, 25)


def test_flag_dependence_survives_conditioning():
    # Ten type-1 and one type-0 signs, plus one unused flag.
    # The average flag mean at a fixed population differs from its
    # uniform average even though the selected eleven types are fixed.
    a = (1, 10, 0, 0)
    n = (41, 400, 0, 0)
    assert sum(n) == 441 and 66+j.cost(a)+4 == 80
    mean = Q(sum((3-2*k)*(n[k]-a[k]) for k in range(4)), 3*430)
    assert mean == Q(510, 1290) and mean != 0


def test_light_leakage_signs():
    # Direct real DFT at the fourth roots checks the constant term.
    # The two marked singles contribute a nonzero constant after tying.
    for w in (56, 76, 88, 96):
        t = Q(100-w, 100+w)
        constant = sum(11*z*z+2 for z in (1, 1j, -1, -1j))/4
        assert constant == 2
        assert Q(2)*t**2*(1+Q(w, 100))**6 == 2*(1+Q(w, 100))**4*(1-Q(w, 100))**2
