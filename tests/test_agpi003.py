from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json

import pytest

from research.agpi003 import attack as a, census as c


def test_all_laws_all_plans():
    stats, flags = c.census()
    recorded = json.loads(Path(c.__file__).with_name("counts.json").read_text())
    assert json.loads(json.dumps(stats)) == recorded["box"]
    assert list(map(str,c.weights())) == recorded["weights"]
    assert str(sum(map(abs,c.weights()))) == recorded["interpolation_norm"]
    a.check_all(flags)
    # No single or pair needs a different ordering to obtain its best budget.
    assert all((not (m & 7) or m & 4) and (not m or m & 32) for m in flags)


def test_attack_rejects_wrong_sufficiency():
    _, flags = c.census(3)
    flags[0] ^= 1
    with pytest.raises(ValueError):
        a.check_all(flags,3)


def test_zero_cost_not_possible():
    assert c.gain((0,0,0),4) != c.gain((1,0,0),4)
    assert c.gain((0,0,0),4) != c.gain((0,0,1),4)


@pytest.mark.parametrize("pair",c.PAIRS)
def test_two_reading_traps(pair):
    for base in [(45,0,0),(45,45,45)]:
        other = c.shift(base,c.contrast(*pair))
        assert all(c.gain(base,d)==c.gain(other,d) for d in pair)
        assert c.gain(base,4)!=c.gain(other,4)
        assert max(map(abs,other))<=90
        assert (min(other)<0) == (base[1]==0)
        lo,hi = a.derivative_range(other)
        assert 0 < lo <= hi <= 15*8192


def test_permuted_twin():
    p,q = (2,6,1),(6,1,2)
    assert sorted(p)==sorted(q)
    assert [c.gain(p,d) for d in (1,2,4)] == [9,42,354]
    assert [c.gain(q,d) for d in (1,2,4)] == [9,42,534]


def test_linear_truth():
    p = (45,0,0)
    for d in c.PROBES:
        q = (45-d*d,1,0)
        assert c.gain(q,d)==45 and c.gain(q,4)!=45
        assert c.gain(q,4)==5*c.gain(q,2)-4*c.gain(q,1)
    assert c.gain(p,4)==c.gain(p,1)==45
    assert c.gain((0,0,45),4)==256*c.gain((0,0,45),1)


def test_noise_intersections():
    assert a.possible_deltas(1) == {(i,i,i):(i,0,0) for i in range(-2,3)}
    assert a.decode(45,45,45)==45
    assert [c.gain((a0,0,0),4) for a0 in (44,46)]==[44,46]


@pytest.mark.parametrize("law",[(0,0,0),(90,90,90),(45,45,45),(3,4,8)])
def test_full_plan_noise(law):
    fixed = [c.gain(law,d) for d in c.PROBES]
    target = c.gain(law,4)
    raw_errors = []
    for err in product((-1,Q(-2,3),0,Q(1,2),1),repeat=3):
        data = [x+y for x,y in zip(fixed,err)]
        assert a.decode(*data)-target==err[0]
        raw_errors.append(sum(x*y for x,y in zip(data,c.weights()))-target)
    assert (min(raw_errors),max(raw_errors))==(-15,15)


def test_rational_relaxation():
    laws = [tuple(Q(k,15) for k in row) for row in [(12,65,43),(78,25,47)]]
    gaps = [c.gain(laws[1],i)-c.gain(laws[0],i) for i in (1,2,3,4)]
    assert gaps == [2,-2,2,30]
    assert all(0<=x<=90 for law in laws for x in law)


def test_small_prior_error():
    # Coefficient changes of at most 33/1500 suffice for a 15-fold ambiguity
    # at radius 1/100 when the integer prior is only approximate.
    base = (45,45,45)
    shift = (Q(33,1500), Q(-20,1500), Q(2,1500))
    worlds = [c.shift(base,shift,i) for i in (-1,1)]
    assert [abs(c.gain(worlds[1],d)-c.gain(worlds[0],d)) for d in (1,2,3,4)] == [
        Q(1,50),Q(1,50),Q(1,50),Q(3,10)]


@pytest.mark.parametrize("law",[(2,6,1),(6,1,2),(90,90,90),(49,-5,1),(54,-10,1),(81,-13,1)])
def test_exact_ring(law):
    for x in product(range(5),repeat=4):
        y = a.ring_step(x,law)
        assert sum(y)==sum(x)
        assert min(x)<=min(y)<=max(y)<=max(x)
        assert sum(t*t for t in y)<=sum(t*t for t in x)
        assert a.ring_step(x[::-1],law)==y[::-1]
        assert a.ring_step(x[1:]+x[:1],law)==y[1:]+y[:1]
