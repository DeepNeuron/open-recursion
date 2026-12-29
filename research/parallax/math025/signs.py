"""Exploratory sign-preserving repair. All decisions use exact fractions."""
import json
from pathlib import Path
import importlib.util

SPEC = importlib.util.spec_from_file_location("math025_tail", Path(__file__).with_name("audit.py"))
a = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(a)
Q = a.Q
NODES = (-197, -441, -133, -259, 381, -415)
BOUNDARY = (65, -439, -441)
MARGIN = (131, -259, -383)


def moment(j):
    return sum(a.W[x]*x**j for x in a.GRID)


def old(x):
    return a.BASE[abs(x)]*(1 if x > 0 else -1)


def separator():
    # Integrate x*p(x) exactly from six values of an odd degree-11 p.
    levels = range(1, 12, 2)
    weights = a.solve([[x**j for x in NODES] for j in levels],
                      [moment(j+1) for j in levels])
    assert all(old(x) > 0 for x in NODES)
    assert min(weights[:2]) > 0 and max(weights[2:]) < 0
    for j in levels:
        assert sum(w*x**j for w, x in zip(weights, NODES)) == moment(j+1)
    assert sum(weights[:2]) < a.N*a.A
    return weights


def coefficients():
    js = range(1, 14, 2)
    matrix = [[x**j for j in js] for x in BOUNDARY+MARGIN]
    matrix.append([moment(j+1) for j in js])
    c = a.solve(matrix, [1]*3+[Q(4, 5)*old(x) for x in MARGIN]+[a.N*a.A])
    assert c[-1]
    return c


def table():
    c = coefficients()
    return {x: sum(v*x**(2*j+1) for j, v in enumerate(c)) for x in a.GRID}


def run():
    p = table()
    q = a.optimum(11, a.CONTACTS[11])
    assert a.BASE[441] == p[441] == -1 and q[441] == 1
    assert min(p[x]/old(x) for x in a.GRID) == Q(4, 5)
    error = max(abs(p[x]-old(x)) for x in a.GRID)
    assert error < Q(135, 1000)
    flips = sum(a.W[x] for x in a.GRID if q[x]*old(x) < 0)
    assert 0 < flips < Q(21, 10**11)
    return dict(first_moment_cap=sum(separator()[:2]), required=a.N*a.A,
                sign_change_probability_at_99=flips,
                worst_error_at_117=error, replacement=a.metrics(p, 13))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    print(json.dumps(run(), default=a.display, indent=2))
