"""Rational replay of the finite constraint network. No LP solver required."""
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from math import prod
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location('previous', HERE.parent/'math031/audit.py')
m = module_from_spec(spec)
spec.loader.exec_module(m)
joint = m.joint
A = [a for a in m.profiles(11) if 14 <= m.K(a) <= 15]
D, SCALE = 10**9, 10**12


def read(name):
    return json.loads((HERE/(name+'.json')).read_text())


def rule(w, row):
    """Check exact response to every allowed character profile."""
    raw, pair, n, grids, den, obs = row
    g = list(map(tuple, raw))
    assert len(g) == len(set(g)) == len(w) and all(a in A for a in g)
    assert all(isinstance(x, int) and x > 0 for x in w)
    if not pair:
        assert len(w) == 1
        return joint.rule(row)*w[0]
    i, j = pair
    a, b = g
    assert j == i+1 and 0 <= i < j < 4
    assert b[i] == a[i]-1 and b[j] == a[j]+1
    assert len(n) == len(grids) == 4 and sum(n) == 441 and den > 0
    assert all(r <= s for t in g for r, s in zip(t, n))
    cost = joint.UNIT*Q(sum(abs(z) for x, y, z in obs), den)
    direct = {}
    for k, xs in enumerate(grids):
        if k in pair:
            assert not xs
            continue
        assert a[k] == b[k] and len(set(xs)) == len(xs) == a[k]+1
        c = [Q(m.P[k]**a[k], prod(x-y for y in xs if x != y)) for x in xs]
        cost *= sum(map(abs, c))
        direct[k] = [sum(z*joint.char(n[k], x, r) for x, z in zip(xs, c))
                     for r in range(14)]

    @cache
    def response(r, s):
        if (r+s-a[i]-a[j]) % 2:
            return 0
        return Q(sum(z*joint.char(n[i], x, r)*joint.char(n[j], y, s)
                     for x, y, z in obs), den)

    target = dict(zip(g, w))
    for h in m.allowed:
        z = prod(axis[h[k]] for k, axis in direct.items())
        if z:
            z *= response(h[i], h[j])
        assert z == target.get(h, 0)*joint.probability_factor(h)
    return cost


def components(edges):
    parts = [{i} for i in range(len(A))]
    for i, j in edges:
        assert parts[i] != parts[j], 'cycle'
        group = parts[i] | parts[j]
        for k in group:
            parts[k] = group
    return sorted(map(len, set(map(frozenset, parts))))


def replay(rows, labels):
    nodes, local = labels
    assert [tuple(a) for a, _, _ in nodes] == A
    global_x = [Q(x, SCALE) for _, x, _ in nodes]
    baseline = [Q(x, SCALE) for _, _, x in nodes]
    caps = [joint.rule(m.single(a)) for a in A]
    assert all(0 <= x <= c and 0 <= y <= c for x, y, c in zip(global_x, baseline, caps))
    blocks = {(i, j): (Q(x, SCALE), Q(y, SCALE)) for i, j, x, y in local}
    assert len(blocks) == len(local) == 30
    for (i, j), (x, y) in blocks.items():
        assert 0 <= x <= caps[i] and 0 <= y <= caps[j]
        assert x+y >= baseline[i]+baseline[j]
    control = m.weights()
    repair = control.copy()
    for a, b, t in [((3,3,3,2), (4,2,3,2), 10), ((3,4,2,2), (2,5,2,2), 16)]:
        repair[a] -= Q(t, 10000)
        repair[b] += Q(t, 10000)
    ratios = [[], []]
    total, loads, seen = Q(0), Counter(), set()
    for w, row in rows:
        c = rule(w, row)
        total += c/D
        g = list(map(tuple, row[0]))
        ids = tuple(map(A.index, g))
        for a, t in zip(g, w):
            loads[a] += t
        assert sum(t*global_x[i] for i, t in zip(ids, w)) <= c
        if len(g) == 2:
            seen.add(ids)
            assert sum(t*z for t, z in zip(w, blocks[ids])) <= c
        for values, out in zip([control, repair], ratios):
            out.append(abs(sum(t*values[a] for a, t in zip(g, w)))/c)
    assert seen == set(blocks) and len(rows) == 38 and loads == Counter({a: D for a in A})
    sizes = components(seen)
    assert len(sizes) == 11 and sizes[-1] == 17
    assert sum(baseline) > Q(52572, 10**5)
    assert Q(516363, 10**6) < sum(global_x) <= total < Q(516365, 10**6)
    assert m.needed() > Q(524060, 10**6) and Q(524060, 10**6)-total > Q(7695, 10**6)
    fails = [sum(x > 1 for x in r) for r in ratios]
    assert fails == [23, 22]
    return total, sum(global_x), sum(baseline), sizes, fails, max(ratios[1])


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    cap, lower, disjoint, sizes, fails, peak = replay(read('weighted'), read('labels'))
    print(f'simultaneous interval [{float(lower):.12f}, {float(cap):.12f}]')
    print(f'disjoint lower {float(disjoint):.12f}, components {sizes}')
    print(f'violations {fails}, repair peak {float(peak):.9f}')
