"""Exact checks for the degree-80 boundary. Python 3.12, no optimizer."""
from fractions import Fraction as Q
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from math import comb, prod
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location('previous', HERE.parent/'math027/audit.py')
previous = module_from_spec(spec)
spec.loader.exec_module(previous)
a, phase = previous.a, previous.phase
N = 441
FALL = prod(range(431, 442))
PROB = (1, 3, 3, 1)  # numerators over eight
PROFILE = (2, 5, 3, 1)


def profiles():
    for i, j, k in product(range(12), repeat=3):
        l = 11-i-j-k
        if l >= 0 and 13 <= j+2*k+3*l <= 14:
            yield i, j, k, l


def cost(row):
    alpha, counts, grids = row
    assert len(alpha) == len(counts) == len(grids) == 4
    assert sum(counts) == N and min(counts) >= 0
    bound = Q(FALL, 1024)
    for r, m, p, xs in zip(alpha, counts, PROB, grids):
        assert len(xs) == len(set(xs)) == r+1
        assert all(abs(x) <= m and (m-x) % 2 == 0 for x in xs)
        weights = [Q(1, prod(x-y for y in xs if y != x)) for x in xs]
        for t in range(r+1):
            assert sum(w*x**t for w, x in zip(weights, xs)) == (t == r)
        bound *= Q(p, 8)**r * sum(map(abs, weights))
    return bound


def bounds(rows):
    assert sorted(tuple(row[0]) for row in rows) == sorted(profiles())
    costs = {tuple(row[0]): cost(row) for row in rows}
    assert len(costs) == 39
    assert sum(costs.values()) < Q(481, 1000)
    assert sum(v for r, v in costs.items() if sum(i*j for i, j in enumerate(r)) == 14) < Q(284, 1000)
    assert costs[PROFILE] < Q(72, 1000)
    return costs


def threshold():
    # Recompute the interpolation weights and replay all old disk constraints.
    phase.obstruction()
    weights, _ = phase.f.quadrature()
    def gain(j):
        return 2**(j-1)*sum(w*phase.layer(x, j) for x, w in zip(phase.f.NODES, weights))/comb(N, j)
    assert 32**2*Q(33, 32)**39 < 4096
    limit13 = Q(1+128+4096+4096, 2**39)
    assert 13*limit13*Q(4, 3)**39 < Q(15, 1000)
    need = (N*a.A - sum(map(abs, weights)) - abs(gain(13))*limit13)/abs(gain(11))
    assert need > Q(524, 1000)
    assert Q(1015, 1000)*Q(504, 1000)+Q(1, 10**42) < Q(512, 1000)
    rows = [tuple(map(int, line.split())) for line in
            (phase.HERE/'phase.txt').read_text().splitlines()]
    for j, ceil in enumerate((561, 148, 40, 11)):
        k = 14-4*j
        value = sum(c*phase.power(x, y, k)[part]*w**j for x, y, w, part, c in rows)
        error = abs((j == 0) - Q(value, 10**(100+6*k+3*j)))
        assert ceil-1 < 1000*error < ceil
    assert 512000+561*21 < 524000
    return need


def logical():
    # Recover every Fourier order of the conditional mean of the cubic control.
    # K_j is expanded as a polynomial in S using its three-term recurrence.
    p, den = previous.routing(3)
    old, poly, levels = {}, {0: Q(1)}, {}
    for r in range(12):
        if r % 2:
            levels[r] = sum(c*d*comb(t, h)*a.avg(N, i+h, j+t-h, k)
                            for (i, j, k), c in p.items()
                            for t, d in poly.items() for h in range(t+1))/den
        new = {t+1: c for t, c in poly.items()}
        for t, c in old.items():
            new[t] = new.get(t, 0) - (N+1-r)*c
        old, poly = poly, {t: c/(r+1) for t, c in new.items()}
    assert levels[1] == N*a.A
    assert max(i+j for i, j, k in p) == 11
    for s in range(-N, N+1, 2):
        assert abs(sum(v*phase.layer(s, r)/comb(N, r) for r, v in levels.items())) < 1
    return levels


def amplification(alpha, counts):
    return prod(prod(range(n-r+1, n+1))*Q(8, p)**r
                for n, r, p in zip(counts, alpha, PROB))/FALL


def relaxation(levels):
    q = levels[11]/1024
    assert Q(-615, 1000) < q < Q(-614, 1000)
    counts = [80, 201, 120, 40]
    # Largest benefit of adding a block vs smallest loss of removing one.
    assert max(Q(n+1, n+1-r) for n, r in zip(counts, PROFILE)) <= min(
        Q(n, n-r) for n, r in zip(counts, PROFILE))
    peak = abs(q)*amplification(PROFILE, counts)
    assert Q(987, 1000) < peak < Q(989, 1000)
    assert 6*sum(PROFILE)+sum(i*r for i, r in enumerate(PROFILE)) == 80
    assert levels[1] > 9 and phase.f.wave_num(N) == -(2*N)**21
    return peak


def run():
    costs = bounds(json.loads((HERE/'nodes.json').read_text()))
    need = threshold()
    levels = logical()
    peak = relaxation(levels)
    for name, x in [('required |q11| above', need), ('K=13,14 budget', sum(costs.values())),
                    ('remaining mass above', need-sum(costs.values())),
                    ('control q11', levels[11]/1024), ('one-profile cap', costs[PROFILE]),
                    ('maximum common-phase amplitude', peak), ('all k=3, all +', levels[1])]:
        print(f'{name} {float(x):.9f}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    run()
