"""Direct relay histories, independent masks and adversarial controls."""
from fractions import Fraction as Q
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from pathlib import Path

import pytest

src = Path(__file__).resolve().parents[1]/'research/parallax/math036/audit.py'
spec = spec_from_file_location('temporal36', src)
a = module_from_spec(spec)
spec.loader.exec_module(a)


def test_replay():
    a.relay()
    a.layers()
    a.phases()


def test_read_before_shift():
    # Synchronous incoming-spoke updates from the MATH-035 patch.
    g = a.load('patch_for_memory', 'math035/audit.py')
    _, stars = g.patch()
    for seed in product([0,1], repeat=9):
        state, out = list(seed), []
        for _ in range(9):
            out.append(state[-1])
            new = [state[0]]
            for t,(x,_) in enumerate(g.LINKS):
                u = stars[g.PATH[t]]
                spoke = x in u[1+state[t]]
                new.append(int(spoke != (x in u[1])))
            state = new
        assert out == list(reversed(seed))
        assert sum(out) == sum(seed)
        assert state[-1] == seed[0]
        if seed[0] != seed[-1]:
            # Sampling after each shift silently duplicates the source.
            assert sum(out[1:]+[state[-1]]) != sum(seed)


def test_fold_attains_cap_and_pays_full_degree():
    scores = []
    for xs in product([-1,1], repeat=9):
        y = xs[0]
        for i, x in enumerate(xs[1:]):
            y = max(x,y) if i%2 == 0 else min(x,y)
        scores.append((y, xs))
    assert Q(sum(y*sum(xs) for y,xs in scores), 512) == Q(341,256)
    assert sum(y*a.prod(xs) for y,xs in scores) != 0


def test_physical_degrees():
    xs = list(product([-1,1], repeat=9))
    def degree(f):
        return max(mask.bit_count() for mask in range(512) if
                   sum(f(row)*a.prod(v for i,v in enumerate(row) if mask >> i & 1)
                       for row in xs))
    assert degree(sum)==1
    assert degree(lambda row: 1 if sum(row)>0 else -1)==9
    assert degree(a.prod)==9
    assert sum(a.prod(row)*sum(row) for row in xs)==0


def test_moment_transition():
    # A previous state with nonzero mean and nonzero alignment.
    rows = list(product([-1,1], repeat=4))
    for gate in product([-1,1], repeat=4):
        ys = [gate[2*int(max(r[:3])==1)+int(r[3]==1)] for r in rows]
        assert a.update(Q(3,4),Q(3,4),gate) == (
            Q(sum(ys),16), Q(sum(y*sum(r) for y,r in zip(ys,rows)),16))


def test_drop_intervals():
    xs = a.contacts(11)
    assert xs[:4] == [[65],[305],[433],[-193]]
    intervals = xs[4]+xs[5]
    edges = [e for x,y in zip(intervals[::2],intervals[1::2]) for e in range(x,-y,2)]
    assert len(edges)==len(set(edges)) and min(edges)>0
    # Lower degree in the conditional relaxation would fail the score test.
    assert sum(a.dual(9)) < a.B
    # A high correction cannot be discarded solely because it is small.
    assert a.gain(33,35,a.dual(33)) > 1807


def test_bad_bias_and_incomplete_cover(monkeypatch):
    with pytest.raises(AssertionError):
        a.envelope(35,0,75,5)
    monkeypatch.setitem(a.BIASES,37,a.BIASES[37][:-1])
    with pytest.raises(AssertionError):
        a.phases()


def test_conjugate_contamination():
    # A 37-factor term with only two cubic flags contributes to frequency
    # (35,0) if the marked type-one factor is the negative frequency.
    types = [1,1]+[0]*35
    assert sum(sum(types)-2*k == 0 for k in types) == 2
    # It vanishes after linear interpolation of r^2 at zero.
    r = Q(97,100)
    assert (2*r**37/r**35-r*r*2)/(1-r*r)==0
