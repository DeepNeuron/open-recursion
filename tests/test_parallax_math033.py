"""Independent geometric and sign-identification controls."""
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
from math import ceil, cos, sin, tau
from pathlib import Path

import pytest

root = Path(__file__).resolve().parents[1]/'research/parallax/math033'
spec = spec_from_file_location('coloring', root/'audit.py')
m = module_from_spec(spec)
spec.loader.exec_module(m)


def test_full_replay():
    m.run()


def test_crossings_by_cartesian_solution():
    # Independent floating check of the 2,890 crossings. Exact labels in geometry.py.
    e = [(cos(j*tau/5), sin(j*tau/5)) for j in range(5)]
    shift = [x/37 for x in m.geo.SHIFT]
    for i, j in combinations(range(5), 2):
        (a,b), (c,d) = e[i], e[j]
        for x, y in product(range(-8, 9), repeat=2):
            u, v = x-shift[i], y-shift[j]
            X, Y = (u*d-b*v)/(a*d-b*c), (a*v-u*c)/(a*d-b*c)
            r = next(m.geo.corners(i,j,x,y))
            for k in range(5):
                if k not in (i,j):
                    assert r[k] == ceil(X*e[k][0]+Y*e[k][1]+shift[k])


def test_merged_near_neighbors_rejected():
    for _, pts, colors, r, c, center, count in m.cases():
        i, j = next((i,j) for i,j in combinations(range(441), 2)
                    if m.geo.distance(pts[i], pts[j]) == 1 and colors.count(colors[i]) == 2 and colors.index(colors[i]) == i
                    and colors.count(colors[j]) == 1)
        other = colors.index(colors[i], i+1)
        colors[j], colors[other] = colors[i], colors[j]
        assert colors[i] == colors[j]
        with pytest.raises(AssertionError):
            m.check_patch(pts, colors, r, c, center, count)


def test_color_collision_can_alias_cubic_as_linear():
    for n in (2, 3):
        color = [0, 1, n-1]
        def moment(j):
            return sum(x[j]*x[color[0]]*x[color[1]]*x[color[2]]
                       for x in product((-1,1), repeat=n))//2**n
        assert sum(map(moment, range(n))) == (n == 2)


def test_too_small_for_one_more_color():
    # The 351-sign control must clear the true target, not just 9.26.
    limit, seen = m.check_signal()
    assert limit < 441*m.prev.wave.a.A < seen
