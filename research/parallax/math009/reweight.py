"""Exploratory follow-up. Can four price tokens repair the constant-one test?"""
from itertools import combinations, product
from math import lcm
from audit import chi, contacts, demand, energies, walsh


def compositions(m, k):
    if k == 1:
        yield (m,)
        return
    for i in range(m+1):
        for rest in compositions(m-i, k-1):
            yield (i,)+rest


def repair(f, n, grid=4):
    N = len(f)
    bits = [1 << i for i in range(n)]
    c = walsh(f)
    d = 2 if n == 3 else max(s.bit_count() for s,u in enumerate(c) if u)
    v, e = energies(f, c, bits)
    E = max(e)
    active = [b for b,u in zip(bits,e) if u == E]
    scale = lcm(*range(1, d+1))
    for p in compositions(grid, len(active)):
        den = grid*E*v
        B = [0]+[(2*grid*E-v*sum(a for a,b in zip(p,active) if b&s))*c[s]
                 for s in range(1, N)]
        g = walsh(B)
        if n == 3:
            lo = max((-chi(x,7)*g[x] for x,y in enumerate(f)
                      if y*chi(x,7) >= 0), default=0)
            g = [z+lo*chi(x,7) for x,z in enumerate(g)]
        if not all(y*z >= 0 and (y or not z) for y,z in zip(f,g)):
            continue
        nu = [y*z for y,z in zip(f,g)]
        demand(sum(nu) == den, 'mass', f, p)
        rows = [0]*n
        for s in range(N):
            k = s.bit_count()
            if k > d:
                continue
            direct = sum(a*y*chi(x,s) for x,(y,a) in enumerate(zip(f,nu)))
            demand(direct == N*B[s], 'moment', f, p, s)
            for i,b in enumerate(bits):
                if b & s:
                    rows[i] += direct**2 * (scale//k)
        if max(rows)*v*v <= scale*den**2*N**2*E:
            return p
    return None


def run(n):
    if n == 3:
        tables = (f for f in product((-1,0,1),repeat=8)
                  if len(set(f)) > 1 and not walsh(f)[7])
    else:
        tables = (tuple(1 if i in pos else -1 for i in range(16))
                  for pos in combinations(range(16),8))
    bits = [1 << i for i in range(n)]
    bad = [f for f in tables if max(contacts(f,bits,n == 3) or [0]) > 1]
    return len(bad), sum(repair(f,n) is not None for f in bad)


if __name__ == '__main__':
    for n in (3,4):
        print(n, *run(n))
