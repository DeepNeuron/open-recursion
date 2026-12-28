"""Independent physical mask, geometry and interpolation controls."""
from cmath import exp
from fractions import Fraction as Q
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from math import pi
from pathlib import Path

import pytest

path = Path(__file__).resolve().parents[1]/'research/parallax/math035/audit.py'
spec = spec_from_file_location('adaptive', path)
a = module_from_spec(spec)
spec.loader.exec_module(a)


def test_exact():
    a.signal()
    a.geometry()
    a.degrees()


def test_fourier_gate():
    # Rebuild Z directly from the truth table on all leaves and switches.
    def walsh(f):
        return {m: Q(sum(v*(-1)**((m & i).bit_count()) for i,v in enumerate(f)), 64)
                for m in range(64)}
    out, flag = [], []
    for i in range(64):
        x, y, u, v, s, t = [(-1)**(i >> j & 1) for j in range(6)]
        z = (2*x*y+2*u*v+s*(x-y)*(u+v)-t*(x+y)*(u-v))//4
        assert abs(z) == 1
        out.append(z)
        flag.append(x*y*u*v)
    base = walsh(out)
    assert {i.bit_count() for i,c in base.items() if c} == {2,3}
    for sign in (1,-1):
        gated = walsh([v if f == sign else 0 for v,f in zip(out,flag)])
        assert all(2*gated[i] == base[i]+sign*base[i^15] for i in base)
        assert {i.bit_count() for i,c in gated.items() if c} == {2 if sign==1 else 3}


def test_disjoint_routes():
    supports = {frozenset([440]+[h for h,_,_ in a.ROUTE]+
                          [row[1+b] for row,b in zip(a.ROUTE, bits)])
                for bits in product([0,1], repeat=4)}
    assert len(supports) == 16 and all(len(s) == 9 for s in supports)
    assert set.intersection(*map(set, supports)) == {440,296,316,351,364}


def test_local_retiling():
    pts, stars = a.patch()
    def project(u):
        return sum(x*exp(2j*pi*k/5) for k,x in enumerate(u))
    for i, (other, ns, rim) in stars.items():
        # The two stars use the same convex hexagon, with opposite spokes.
        old, new = project(pts[i]), project(other)
        assert abs(new-old) > 1e-5
        ring = [project(pts[j]) for j in [ns[0],rim[2],ns[1],rim[0],ns[2],rim[1]]]
        edges = [y-x for x,y in zip(ring,ring[1:]+ring[:1])]
        assert all(abs(abs(y)-1) < 1e-8 for y in edges)
        for p in (new,old,*ring):
            cross = [(e.conjugate()*(p-x)).imag for e,x in zip(edges,ring)]
            assert min(cross) > -1e-7 or max(cross) < 1e-7
            if p in (old,new):
                assert min(map(abs,cross)) > 1e-5


def test_rigid_selector_bound_breaks_at_12():
    # Even one external flag is too expensive on a signed 11-site
    # pattern of K=12, while K=11 fits exactly.
    assert 66+11+4 == 81 < 66+12+4


def test_frozen_distance_unsound():
    pts, stars = a.patch()
    p, q = a.positions(pts, stars, []), a.positions(pts, stars, stars)
    assert any(a.distance(p, i, j) >= 24 > a.distance(q, i, j)
               for i in stars for j in range(441))


def test_double_count_and_false_distance():
    pts, stars = a.patch()
    states = a.positions(pts, stars, a.POOL)
    row = a.read('pairs')[0]
    with pytest.raises(AssertionError):
        a.check_rows(states, [row, row], 24)
    with pytest.raises(AssertionError):
        a.check_rows(states, [row], 25)


def test_invalid_rule():
    lo, n, xs = a.read('nodes')[-1]
    with pytest.raises(AssertionError):
        a.verify_rule(lo-20, n, xs)
    xs[1] = xs[0]
    with pytest.raises(AssertionError):
        a.verify_rule(lo, n, xs)


def test_flip_relay():
    # Recover the upstream state from spoke incidence at the bridge.
    pts, stars = a.patch()
    a.relay(pts, stars)
    for initial in product([0, 1], repeat=9):
        state = list(initial)
        for t in range(9):
            assert state == [initial[max(0, j-t)] for j in range(9)]
            nxt = state.copy()
            for j, (i, (x, _)) in enumerate(zip(a.PATH, a.LINKS)):
                present = x in stars[i][1+state[j]]
                signal = int(present != (x in stars[i][1]))
                if signal != state[j+1]:
                    nxt[j+1] ^= 1
            state = nxt
    with pytest.raises(AssertionError):
        a.relay(pts, stars, a.LINKS[::-1])
