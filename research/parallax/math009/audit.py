"""Exact replay of PRE-3109. Python integers until reporting ratios."""
from fractions import Fraction as Q
from itertools import combinations, product
import json
from math import lcm


def demand(condition, *details):
    if not condition:
        raise ArithmeticError(details)


def chi(x, s):
    return 1 - 2*((x & s).bit_count() % 2)


def walsh(values):
    out = list(values)
    step = 1
    while step < len(out):
        for j in range(0, len(out), 2*step):
            for i in range(j, j+step):
                a, b = out[i], out[i+step]
                out[i], out[i+step] = a+b, a-b
        step *= 2
    return out


def energies(f, coeff, bits):
    # All energies here have the common multiplier len(f)^2.
    N = len(f)
    v = N*sum(y*y for y in f) - sum(f)**2
    e = [N*sum((y-f[x ^ b])**2 for x, y in enumerate(f))//4 for b in bits]
    demand(v == sum(a*a for a in coeff[1:]) > 0, 'variance', f)
    for b, u in zip(bits, e):
        demand(u == sum(a*a for s, a in enumerate(coeff) if s & b), 'edge', f, b)
    return v, e


def contacts(f, bits, free_cubic):
    N = len(f)
    c = walsh(f)
    v, e = energies(f, c, bits)
    M = max(e)
    active = sum(b for b, u in zip(bits, e) if u == M)
    a = active.bit_count()
    # beta_s = N * B_s / den. The inverse gives signed vertex
    # probabilities (not densities), with the same denominator den.
    den = a*M*v
    B = [0]+[(2*a*M-v*(active & s).bit_count())*c[s] for s in range(1, N)]
    g = walsh(B)
    d = max(s.bit_count() for s in range(N) if c[s])
    if free_cubic:
        demand(d <= 2, 'degree', f)
        d = 2
        # At zeros require g + t*chi = 0. At contacts require
        # f*(g+t*chi) >= 0. Integral endpoints suffice.
        lo, hi = [], []
        for x, y in enumerate(f):
            z = -chi(x, 7)*g[x]
            if y*chi(x, 7) >= 0:
                lo.append(z)
            if y*chi(x, 7) <= 0:
                hi.append(z)
        low, high = max(lo, default=None), min(hi, default=None)
        if low is not None and high is not None and low > high:
            return None
        t = low if low is not None else high
        g = [u + t*chi(x, 7) for x, u in enumerate(g)]
    elif any(y*z < 0 for y, z in zip(f, g)):
        return None
    nu = [y*z for y, z in zip(f, g)]
    demand(min(nu) >= 0 and sum(nu) == den and
           all(y or not z for y, z in zip(f, g)), 'support', f)
    scale = lcm(*range(1, d+1))
    sums = [0]*len(bits)
    for s in range(N):
        k = s.bit_count()
        if k > d:
            continue
        direct = sum(p*y*chi(x, s) for x, (p, y) in enumerate(zip(nu, f)))
        demand(direct == N*B[s], 'contact equation', f, s)
        for i, b in enumerate(bits):
            if b & s:
                sums[i] += direct**2 * (scale//k)
    # Normalize by V^2 / M, with V=v/N^2 and M(actual)=M/N^2.
    return [Q(u*v*v, scale*den**2*N**2*M) for u in sums]


def panel(n):
    bits = [1 << i for i in range(n)]
    if n == 3:
        tables = (f for f in product((-1, 0, 1), repeat=8)
                  if len(set(f)) > 1 and sum(y*chi(x, 7) for x, y in enumerate(f)) == 0)
    else:
        tables = (tuple(1 if i in pos else -1 for i in range(16))
                  for pos in combinations(range(16), 8))
    record = dict(tables=0, feasible=0, rows=0, rows_above_one=0)
    best = -1
    for f in tables:
        record["tables"] += 1
        ratios = contacts(f, bits, n == 3)
        if ratios is None:
            continue
        record["feasible"] += 1
        for i, ratio in enumerate(ratios):
            demand(ratio <= 8, 'bound', f, i, ratio)
            record["rows"] += 1
            record["rows_above_one"] += int(ratio > 1)
            if ratio > best:
                best = ratio
                record.update(maximum=str(best), table=f, bit=i)
    return record


def recursive(j):
    f = (1, -1)
    for _ in range(j):
        f = tuple((a*b+b*c-c*d+a*d)//2 for a,b,c,d in product(f, repeat=4))
    n, d, N = 4**j, 2**j, len(f)
    bits = [1 << i for i in range(n)]
    c = walsh(f)
    v, e = energies(f, c, bits)
    demand(set(f) == {-1, 1} and v == N*N, 'boolean', j)
    demand(all(not u or s.bit_count() == d for s, u in enumerate(c)), 'level', j)
    demand(max(map(abs, c)) * 2**(d-1) == N, 'peak', j)
    for b, u in zip(bits, e):
        row = sum(Q(z*z, s.bit_count()*N*N) for s, z in enumerate(c) if z and s & b)
        demand(u*d == N*N and row*d*d == 1, 'row', j, b)
    return dict(n=n, d=d, vertices=N, support=sum(bool(y) for y in c),
                variance=str(Q(v,N*N)), influence=str(Q(max(e),N*N)),
                bias=str(Q(max(map(abs,c)),N)), row_square=str(row))


def run():
    return dict(ternary=panel(3), balanced=panel(4),
                recursion=[recursive(j) for j in range(3)])


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
