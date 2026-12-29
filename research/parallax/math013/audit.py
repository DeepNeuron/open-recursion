"""PRE-3113. Compare vertex recursion with masks and attack a depth cutoff."""
from fractions import Fraction as Q
from itertools import product
from math import comb
import json

if __package__:
    from .hierarchy import DEN, experiment, summarize
else:
    from hierarchy import DEN, experiment, summarize


def mask_reference(f):
    # Independently integrate each raw character. The first label is uniform
    # within its mask, with no dependence on the order of vertex smoothing.
    spec = {}
    for s in range(1, 8):
        c = sum((-1)**((x & s).bit_count()) * v for x, v in enumerate(f))
        spec[s] = c*c * (DEN // 64)
    levels = [sum(w for s, w in spec.items() if s.bit_count() >= j)
              for j in (1, 2, 3)]
    hit = [sum(w for s, w in spec.items() if s & b) for b in range(8)]
    outside = [sum(w * (s & ~b).bit_count() // s.bit_count()
                   for s, w in spec.items() if s & b) for b in range(8)]
    return levels, hit, outside


def grid():
    counters = {name: dict(area_equal=0, hit_equal=0, outside_equal=0)
                for name in ('raw', 'abs', 'soft')}
    count = 0
    for f in product((-1, 0, 1), repeat=8):
        if len(set(f)) == 1:
            continue
        count += 1
        levels, hit, outside = mask_reference(f)
        for gate, record in counters.items():
            data = summarize(experiment(f, gate))
            if gate == 'raw':
                assert data == (levels, hit, outside), (f, data)
            e, h, z = data
            assert e[0] == levels[0] >= e[1] >= e[2] >= 0, (f, gate, e)
            assert sum(e) <= sum(levels), (f, gate, e)
            record['area_equal'] += int(sum(e) == sum(levels))
            for b in range(8):
                assert h[b] <= hit[b] and z[b] <= outside[b], (f, gate, b)
                record['hit_equal'] += int(h[b] == hit[b])
                record['outside_equal'] += int(z[b] == outside[b])
    return dict(tables=count, sets_per_gate=count*8, equalities=counters)


def soft_coefficient(m, r):
    # Multiply the actual response by m^2 throughout this calculation.
    scale = Q(1, 16)
    result = 0
    for signs in product((-1, 1), repeat=m):
        x = r * sum(signs)
        result += (-1)**signs.count(-1) * (max(0, x-scale) + min(0, x+scale))
    return result / Q(2**m)


def deep(m):
    if m < 3 or m % 2 == 0:
        raise ValueError("odd block size at least three")
    # Check the alternating map at normalized radius one. It scales with r.
    knots = {0: 0}
    coeff = 0
    for signs in product((-1, 1), repeat=m):
        s = sum(signs)
        value = (-1)**((m-s)//2)
        knots[s] = value
        coeff += value * (-1)**signs.count(-1)
    assert coeff == 2**m
    assert all(abs(knots[x]-knots[y]) <= abs(x-y) for x in knots for y in knots)
    # The scaled parity coefficient is r. Integrate r^2 in squared radius.
    folded = Q(2, m) * (Q(coeff, 2**m)**2 / 2)
    assert m * folded == 1

    # For the fixed threshold every vertex is affine between these knots.
    # Integrate the squared top coefficient with density 2r.
    radii = [Q(0)] + [Q(1, 16*j) for j in range(m, 0, -2)] + [Q(1)]
    values = [soft_coefficient(m, r) for r in radii]
    assert abs(values[-1]) == abs(values[-2]) == Q(comb(m-1, m//2), 16*2**(m-1))
    total = 0
    for x, y, u, v in zip(radii, radii[1:], values, values[1:]):
        a = (v-u)/(y-x)
        b = u-a*x
        total += (a*a*(y**4-x**4)/2 + 4*a*b*(y**3-x**3)/3 + b*b*(y**2-x**2))
    soft = Q(2, m) * total
    assert 0 < soft < folded
    return dict(m=m, depth=m+1, alternating=str(folded), soft=str(soft))


def pairs(m):
    # Enumerate nonzero ordered mixed derivatives of sum x_(2i)x_(2i+1) / m.
    # Use product incidence to obtain the second label, and XOR to predict it.
    masks = [3 << (2*i) for i in range(m)]
    routes = [(i, j) for i in range(2*m) for j in range(2*m) if i != j
              and (1 << i | 1 << j) in masks]
    adaptive = Q(sum((i ^ 1) == j for i, j in routes), len(routes))
    replay = Q(sum((k ^ 1) == j for i, j in routes for k, _ in routes), len(routes)**2)
    assert adaptive == 1 and replay == Q(1, 2*m)
    return dict(m=m, adaptive=str(adaptive), replay=str(replay))


def audit():
    return dict(grid=grid(), deep=[deep(m) for m in range(3, 12, 2)],
                pairs=[pairs(m) for m in range(1, 9)], discrepancies=0)


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2, sort_keys=True))
