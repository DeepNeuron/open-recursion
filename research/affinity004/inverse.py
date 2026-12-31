"""Sharp bounds from integer differences. No enumeration of policy states."""
from math import inf

# Exposed, control, then two offsets. Within each branch the order is early, late.
ZERO, E0, E1, C0, C1, BE, BC = range(7)
LEVELS = ((C0, E0), (C1, E1))
# Late effect minus early effect, or exposed change minus control change.
CHANGE = (C1, E1, E0, C0)


def model(scores, error=0, gap=None, drift=None):
    """gap is exposed minus control offset. Optional control bounds use pre=2."""
    if len(scores) not in (2, 4) or error < 0:
        raise ValueError('Need two or four scores and nonnegative error')
    edges = []

    def interval(i, j, lo, hi):
        edges.extend(((i, j, hi), (j, i, -lo)))

    for v in (E0, E1, C0, C1):
        interval(ZERO, v, 0, 4)
    for v in (BE, BC):
        interval(ZERO, v, -1, 1)
    for i, score in enumerate(scores):
        interval(BE if i < 2 else BC, i+1, score-error, score+error)
    if gap is not None:
        interval(BC, BE, gap, gap)
    if drift is not None:
        for v in (C0, C1):
            interval(ZERO, v, 2-drift, 2+drift)
    return edges


def closure(edges, n=7):
    """An edge i,j,k states z[j]-z[i] <= k. Require all pairs bounded."""
    d = [[0 if i == j else inf for j in range(n)] for i in range(n)]
    for i, j, k in edges:
        d[i][j] = min(d[i][j], k)
    for k in range(n):
        for row in d:
            to_k = row[k]
            for j, onward in enumerate(d[k]):
                if to_k + onward < row[j]:
                    row[j] = to_k + onward
    if any(row[i] < 0 for i, row in enumerate(d)):
        raise ValueError('Incompatible evidence')
    if any(inf in row for row in d):
        raise ValueError('Unbounded pair')
    certify(edges, d)
    return d


def certify(edges, d):
    """Check the three premises of Cert independently of the relaxation.

    A path made entirely of tight edges attains the row's potential
    difference by telescoping. No negative-weight exception is needed.
    """
    for start, row in enumerate(d):
        if row[start] != 0:
            raise ValueError('Nonzero diagonal')
        tight = [[] for _ in d]
        for i, j, cost in edges:
            diff = row[j]-row[i]
            if diff > cost:
                raise ValueError('Row violates an edge')
            if diff == cost:
                tight[i].append(j)
        reached, pending = {start}, [start]
        while pending:
            for target in tight[pending.pop()]:
                if target not in reached:
                    pending.append(target)
                    reached.add(target)
        if len(reached) != len(d):
            raise ValueError('Distance lacks a witnessing path')


def upper(d, a, b, c, e):
    """Return a sharp upper bound and an attaining assignment for b-a+e-c."""
    if d[a][e] + d[c][b] < d[a][b] + d[c][e]:
        b, e = e, b
    shift = d[a][b] - d[c][b]
    raw = [min(u, v + shift) for u, v in zip(d[a], d[c])]
    point = tuple(x-raw[0] for x in raw)
    return d[a][b] + d[c][e], point


def solve(edges):
    d = closure(edges)
    early, late = [(-d[j][i], d[i][j]) for i, j in LEVELS]
    a, b, c, e = CHANGE
    high, high_world = upper(d, a, b, c, e)
    negative, low_world = upper(d, b, a, e, c)
    for val, z in ((high, high_world), (-negative, low_world)):
        assert all(z[j]-z[i] <= k for i, j, k in edges)
        assert z[b]-z[a]+z[e]-z[c] == val
    return (early, late, (-negative, high)), (low_world, high_world)


if __name__ == '__main__':
    import argparse
    import json
    parser = argparse.ArgumentParser(description='Inverse policy contrasts on a four-item panel')
    parser.add_argument('scores', type=int, nargs='+', help='X early, late, optionally control early, late')
    parser.add_argument('--gap', type=int, help='exact exposed minus control measurement offset')
    parser.add_argument('--error', type=int, default=0, help='absolute error per reading')
    parser.add_argument('--drift', type=int, help='bound on control departure from a known pre-score of 2')
    args = parser.parse_args()
    try:
        limits, examples = solve(model(args.scores, args.error, args.gap, args.drift))
    except ValueError as err:
        parser.error(str(err))
    print(json.dumps(dict(early=limits[0], late=limits[1], change=limits[2],
                          witness_order=['zero', 'X early', 'X late', 'control early',
                                         'control late', 'X offset', 'control offset'],
                          change_witnesses=examples), indent=2))
