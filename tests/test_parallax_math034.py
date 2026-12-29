"""Controls for parity cancellation, the placement and the two misaligned tests."""
from cmath import exp
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
from math import comb, pi
from pathlib import Path

import pytest

path = Path(__file__).resolve().parents[1]/'research/parallax/math034/audit.py'
spec = spec_from_file_location('multiscale', path)
a = module_from_spec(spec)
spec.loader.exec_module(a)
sun = a.sun


def test_replay():
    a.run()


def test_independent_complex_geometry():
    p = (1+5**.5)/2
    z = exp(1j*pi/5)
    tiles = {'': (0, 1, z, False)}
    for _ in range(5):
        new = {}
        for s, (x, y, w, obtuse) in tiles.items():
            if obtuse:
                q, r = y+(x-y)/p, y+(w-y)/p
                children = [(r, w, x, True), (q, r, y, True), (r, q, x, False)]
            else:
                u = x+(y-x)/p
                children = [(w, u, y, False), (u, w, x, True)]
            for j, child in enumerate(children):
                new[s+str(j)] = child
        tiles = new
    sites = {k: sum(t[:3])*p**5/3 for k, t in tiles.items()}
    pts = sun.patch()
    assert [s for s, _ in pts] == sorted(sites, key=lambda k: (round(abs(sites[k]), 10), k))[:44]
    all_sites = {0j}
    for s, (u, v, w, t) in pts:
        assert abs((u+p*v+z*(w+p*t))/3-sites[s]) < 1e-10
        for r in range(5):
            pt = z**(2*r)*sites[s]
            for x in [pt, pt.conjugate()]:
                all_sites.add(complex(round(x.real, 8), round(x.imag, 8)))
    assert len(all_sites) == 441
    for m, groups, bound, prefix in sun.layouts(pts):
        # Expand all five rotations, including the wrap, independently.
        for start in range(len(groups)):
            if m == 40:
                blocks = [groups[(start+r)%5] for r in range(5)]
            else:
                blocks = [[j] for j in groups[start]]
            for i, j in combinations(range(5), 2):
                for h, k in product(blocks[i], blocks[j]):
                    x, y = pts[h][0], pts[k][0]
                    if prefix:
                        assert x[:prefix] != y[:prefix]
                    assert abs(z**(2*i)*sites[x]-z**(2*j)*sites[y]) > bound/100


def test_false_range_and_duplicate_address():
    pts = sun.patch()
    m, groups, bound, d = sun.layouts(pts)[0]
    with pytest.raises(AssertionError):
        sun.check(pts, m, groups, bound+1, d)
    with pytest.raises(AssertionError):
        sun.check(pts, m, (groups[1],)+groups[1:], bound, d)


def test_too_small_random_groups():
    # Six signs on one side and seven on the other always leave one sign.
    with pytest.raises(AssertionError):
        a.collision(7)
    a.collision(8)


def test_enumerate_residuals():
    for k in range(2, 9):
        for t in range(min(8, 13-k)+1):
            count = sum(len(set(xs)^set(range(t))) == 1 for xs in combinations(range(8), k))
            assert 8*count <= 3*comb(8, k)


def test_distinct_supports_can_cancel():
    # Character sums are linear even when the two terms collapse to one.
    for y, z in product([-1, 1], repeat=2):
        assert y - y*z*z == 0


def test_all_five_vertex_conflict_graphs():
    # A separate exhaustive check of the per-class chromatic cost.
    edges = list(combinations(range(5), 2))
    masks = []
    for n in range(1, 6):
        masks.append({sum(1 << i for i, (x, y) in enumerate(edges) if c[x] == c[y])
                      for c in product(range(n), repeat=5)})
    for g in range(1024):
        t = next(k for k, level in enumerate(masks) if any(g & p == 0 for p in level))
        assert g.bit_count() >= comb(t+1, 2)
