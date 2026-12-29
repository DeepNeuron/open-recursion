"""Small dual pentagrid patch. The simulation uses edge adjacency only."""
from itertools import combinations, product
from math import ceil, cos, sin, tau

NORMALS = [(cos(i*tau/5), sin(i*tau/5)) for i in range(5)]
OFFSET = (.11, .19, .23, -.17, -.36)


def project(v):
    return tuple(sum(k*u[d] for k, u in zip(v, NORMALS, strict=True))
                 for d in range(2))


def patch(radius=4):
    candidates = {}
    levels = range(-radius, radius + 1)
    for i, j in combinations(range(5), 2):
        (a, b), (c, d) = NORMALS[i], NORMALS[j]
        det = a*d - b*c
        for m, n in product(levels, repeat=2):
            r, s = m - OFFSET[i], n - OFFSET[j]
            x, y = (r*d - b*s)/det, (a*s - r*c)/det
            z = [u*x + v*y + g for (u, v), g in zip(NORMALS, OFFSET, strict=True)]
            if any(abs(t-round(t)) < 1e-9 for k, t in enumerate(z) if k not in (i, j)):
                raise ArithmeticError("ambiguous crossing")
            z[i], z[j] = m, n
            corners = [tuple(ceil(t) + p*(k == i) + q*(k == j)
                             for k, t in enumerate(z))
                       for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))]
            xy = [project(v) for v in corners]
            distance = sum((sum(coord)/4)**2 for coord in zip(*xy))
            key = (round(distance, 10), tuple(sorted(corners)))
            edges = {frozenset((corners[k-1], corners[k])) for k in range(4)}
            candidates[key] = edges, xy
    selected, shared = [], set()
    for _ in range(6):
        key = min(k for k, (edges, _) in candidates.items() if not shared or shared & edges)
        selected.append(candidates.pop(key))
        shared.update(selected[-1][0])
    graph = tuple(tuple(j for j, (b, _) in enumerate(selected) if i != j and a & b)
                  for i, (a, _) in enumerate(selected))
    return graph, [xy for _, xy in selected]
