"""MATH-027. Exact verification without a linear programming dependency."""
from fractions import Fraction as Q
import importlib.util
import json
from math import comb
from pathlib import Path


HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('bypass', HERE.parent/'math026/audit.py')
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
spec = importlib.util.spec_from_file_location('routing_phase', HERE/'phase.py')
phase = importlib.util.module_from_spec(spec)
spec.loader.exec_module(phase)
N = a.N


def basis(cap, count=6):
    return {(i, j, k) for i in range(1+cap//7) for j in range(1+cap//9)
            for k in range(1+min(count, cap//12))
            if (i+j) % 2 and 7*i+9*j+12*k <= cap}


def routing(count=6):
    seed = {}
    filename = 'cubic.txt' if count == 3 else 'routing.txt'
    for row in (HERE/filename).read_text().splitlines():
        i, j, k, c = map(int, row.split())
        assert (i, j, k) not in seed
        seed[i, j, k] = Q(c, a.UNIT*N**(i+j+k))
    assert set(seed) == basis(89, count)
    p, d = a.repair(seed)
    assert max(map(a.degree, p)) == 89 and p[5, 6, 0]
    return p, d


def domain(p, den):
    """Visit all states, folding simultaneous reversal. Exact Horner evaluation."""
    states = bad = peak = 0
    minimum = den
    choose = [[comb(n, k) for k in range(n+1)] for n in range(N+1)]
    for u in range(-(N//2), N+1):
        columns = [[0]*10 for _ in range(7)]
        for (i, j, k), c in p.items():
            columns[k][j] += c*u**i
        for v in range(max(1-u, abs(u)-N), N-abs(u)+1, 2):
            coeff = []
            for row in columns:
                y = 0
                for x in reversed(row):
                    y = y*v+x
                coeff.append(y)
            c0, c1, c2, c3, c4, c5, c6 = coeff
            reference = a.reference(u+v)
            assert reference != 0
            sign = 1 if reference > 0 else -1
            for m in range(abs(u), N-abs(v)+1, 2):
                t = 2*m-N
                y = (((((c6*t+c5)*t+c4)*t+c3)*t+c2)*t+c1)*t+c0
                states += 1
                if abs(y) > peak:
                    peak = abs(y)
                    at = (u, v, t)
                s = sign*y
                if s < minimum:
                    minimum = s
                if s <= 0:
                    bad += choose[N][m]*choose[m][(m+u)//2]*choose[N-m][(N-m+v)//2]
    assert 2*states == comb(N+3, 3) and peak < den
    return dict(states=2*states, maximum=Q(peak, den), at=at,
                least_signed=Q(minimum, den), disagreement=Q(2*bad, 4**N))


def witness(count):
    p, den = routing(count)
    # Truncate only the count powers, then repair both channels again.
    short = {k: Q(c, den) for k, c in p.items() if k[2] <= 2}
    q, d = a.repair(short)
    endpoint = max(abs(a.value(q, N, 0, N)), abs(a.value(q, 0, N, -N)))
    assert endpoint > d
    return dict(**domain(p, den), **a.stats(p, den), truncated_endpoint=Q(endpoint, d))


def dual(name, cap, count):
    """Point evaluations and a multiplier for the zero contrast moment."""
    lines = (HERE/(name+'.txt')).read_text().splitlines()
    lam = int(lines[0])
    rows = [tuple(map(int, line.split())) for line in lines[1:]]
    for u, v, t, _ in rows:
        assert all(x >= 0 and x % 4 == 0 for x in
                   (N+t+2*u, N+t-2*u, N-t+2*v, N-t-2*v))
    scale = 10**100
    norm = Q(sum(abs(x) for _, _, _, x in rows), scale)
    assert norm < Q(926, 100)
    worst = Q(0)
    terms = basis(cap, count)
    for i, j, k in terms:
        low = a.avg(N, i+1, j, k)
        high = a.avg(N, i, j+1, k)
        approx = sum(c*u**i*v**j*t**k for u, v, t, c in rows)
        error = abs((low+high)*scale-lam*(low-high)-approx)/scale
        worst = max(worst, error)
    assert worst < Q(1, 10**60)
    assert max(map(sum, terms)) <= 12
    assert 13**3 * 2**12 * 1000**12 < 10**44
    assert norm+10**44*worst < Q(9261, 1000) < N*a.A
    return dict(terms=len(terms), nodes=len(rows), norm=norm,
                maximum_residual=f'{float(worst):.6e}')


def run():
    return dict(target=N*a.A, physical79=phase.obstruction(), cubic=witness(3),
                sextic=witness(6), cap88=dual('cap88', 88, 6),
                quadratic=dual('quadratic', 89, 2))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    print(json.dumps(run(), default=a.display, indent=2))
