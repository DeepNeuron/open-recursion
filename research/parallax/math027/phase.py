"""Rational phase certificate at physical cap 79, including order 13."""
from fractions import Fraction as Q
from math import comb
from pathlib import Path
import importlib.util

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('floor', HERE.parent/'math026/floor.py')
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)


def power(x, y, k):
    r, s = 1, 0
    for _ in range(k):
        r, s = r*x-s*y, r*y+s*x
    return r, s


def layer(x, j):
    a, b = (441+x)//2, (441-x)//2
    return sum((-1)**l*comb(b, l)*comb(a, j-l) for l in range(j+1))


def obstruction():
    weights, _ = f.quadrature()
    gains = [2**(j-1)*sum(w*layer(x, j) for x, w in zip(f.NODES, weights))
             / comb(441, j) for j in (11, 13)]
    base = sum(map(abs, weights))
    assert base < Q(8659, 1000)
    assert abs(gains[0]) < Q(1166, 1000) and abs(gains[1]) < 12
    assert 32*Q(33, 32)**39 < 128
    assert 13*129*Q(4, 3)**39 / 2**39 < Q(1, 1000)
    assert 129*Q(1, 2)**39 < Q(1, 10**8)
    rows = [tuple(map(int, s.split())) for s in (HERE/'phase.txt').read_text().splitlines()]
    scale = 10**100
    for x, y, w, part, _ in rows:
        assert part in (0, 1) and 0 <= 3*w <= 1000
        assert (x*x+y*y)*(1000+w)**2 <= 10**12*(1000-w)**2
    cost = sum(Q(abs(c), scale)*Q(1000, 1000+w)**33 for _, _, w, _, c in rows)
    assert cost < Q(504, 1000)
    worst = Q(0)
    for j in range(4):
        for k in range(14-4*j):
            m = sum(c*power(x, y, k)[part]*w**j for x, y, w, part, c in rows)
            worst = max(worst, abs(Q(m, scale*10**(6*k+3*j)) - (j == 0)))
    assert worst < Q(1, 10**90)
    assert 441**11 * 4**11 * (1+1323)**3 < 10**48
    assert Q(1001, 1000)*cost+10**48*worst < Q(505, 1000)
    limit = Q(8659, 1000)+Q(1166, 1000)*Q(505, 1000)+Q(12, 10**8)
    assert limit < Q(9269, 1000)
    return dict(nodes=len(rows), norm=cost, maximum_residual=f'{float(worst):.6e}',
                slope_ceiling=limit)
