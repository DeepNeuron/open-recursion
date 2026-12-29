"""Exact primal and dual witnesses for symmetric contact separation.

Tables are ordered by number of minus signs. Coefficients are per mask.
No floating-point optimization or active-set tolerance.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from math import comb, lcm, prod


def require(ok, *case):
    if not ok:
        raise ArithmeticError(case)


@lru_cache(None)
def basis(n):
    # Coefficients of (1-t)^x (1+t)^(n-x) at each Hamming layer x.
    return tuple(tuple(sum((-1)**r * comb(x, r)*comb(n-x, j-r)
                           for r in range(j+1))
                       for j in range(n+1)) for x in range(n+1))


def levels(table):
    n = len(table)-1
    return [Q(sum(comb(n,x)*y*basis(n)[x][j] for x,y in enumerate(table)),
              (1 << n)*comb(n,j)) for j in range(n+1)]


def variance(table):
    n = len(table)-1
    w = [Q(comb(n,x), 1 << n) for x in range(n+1)]
    mean = sum(a*y for a,y in zip(w,table))
    return sum(a*(y-mean)**2 for a,y in zip(w,table))


def input_data(table, d):
    f = tuple(map(Q,table))
    n = len(f)-1
    if not (1 <= d <= n and max(f) == 1 and min(f) == -1):
        raise ValueError("expected feasible cap and two contact labels")
    c = levels(f)
    if any(c[d+1:]):
        raise ValueError("degree cap exceeded")
    v = variance(f)
    require(v == sum(comb(n,j)*c[j]**2 for j in range(1,d+1)), 'variance', f)
    return f, v


def solve(A, b):
    """Solve a square rational system. Skip dependent contact sets."""
    rows = [list(map(Q, r))+[Q(y)] for r,y in zip(A,b)]
    for i in range(len(rows)):
        k = next((k for k in range(i,len(rows)) if rows[k][i]), None)
        if k is None:
            return None
        rows[i], rows[k] = rows[k], rows[i]
        rows[i] = [v/rows[i][i] for v in rows[i]]
        for k, r in enumerate(rows):
            if k != i and r[i]:
                rows[k] = [v-r[i]*u for v,u in zip(r,rows[i])]
    return [r[-1] for r in rows]


def verify(table, d, coeff, law):
    """Check a separator and layer probabilities without solving a system."""
    f, _ = input_data(table, d)
    n = len(f)-1
    c, mu = list(map(Q,coeff)), list(map(Q,law))
    require(len(c) == d+1 and len(mu) == n+1, 'shape')
    require(min(mu) >= 0 and sum(mu) == 1, 'probability', mu)
    require(sum(w*y for w,y in zip(mu,f)) == 0, 'balance')
    h = [sum(a*b for a,b in zip(c,row)) for row in basis(n)]
    for x,y in enumerate(f):
        require(abs(y) == 1 or not mu[x], 'support', x)
        require(abs(y) < 1 or y*h[x] >= 1, 'margin', x)
    cost2 = n*variance(h)
    dual2 = Q(0)
    for j in range(1,d+1):
        beta = sum(mu[x]*f[x]*basis(n)[x][j] for x in range(n+1))/comb(n,j)
        dual2 += comb(n,j)*beta**2/n
    require(cost2*dual2 == 1, 'primal-dual gap', f, c, mu, cost2, dual2)
    return cost2


def separate(table, d):
    f, _ = input_data(table, d)
    n = len(f)-1
    contacts = [x for x,y in enumerate(f) if abs(y) == 1]
    K = basis(n)
    for size in range(2,min(d+1,len(contacts))+1):
        for support in combinations(contacts,size):
            y = [f[x] for x in support]
            if min(y) == max(y):
                continue
            A = [[sum(Q(K[x][j]*K[z][j],comb(n,j)) for j in range(1,d+1))
                  for z in support]+[1] for x in support]
            sol = solve(A+[[1]*size+[0]], y+[0])
            if sol is None or any(a*b < 0 for a,b in zip(sol,y)):
                continue
            coeff = [sol[-1]]+[sum(sol[i]*K[x][j] for i,x in enumerate(support))
                               /comb(n,j) for j in range(1,d+1)]
            if any(f[x]*sum(a*b for a,b in zip(coeff,K[x])) < 1 for x in contacts):
                continue
            law = [Q(0)]*(n+1)
            for x,a in zip(support,sol):
                law[x] = f[x]*a
            mass = sum(law)
            if not mass:
                continue
            law = [w/mass for w in law]
            return coeff, law, verify(f,d,coeff,law)
    raise ArithmeticError(('missing certificate',f,d))


def maximum(n, d):
    """Enumerate layer vertices up to sign by Lagrange interpolation."""
    weights = [comb(n,x) for x in range(n+1)]
    count = valid = 0
    top, bottom = -1, 1
    best = None
    for xs in combinations(range(n+1),d+1):
        den = [prod(x-y for y in xs if x != y) for x in xs]
        L = lcm(*den)
        # Evaluate the more distant extrapolation points early.
        order = sorted((x for x in range(n+1) if x not in xs),
                       key=lambda x: -abs(prod(x-y for y in xs)))
        rows = [[L//a*prod(x-z for z in xs if y != z)
                 for a,y in zip(den,xs)] for x in order]
        for rest in product((-1,1), repeat=d):
            count += 1
            if all(t == 1 for t in rest):
                continue  # the constant vertex
            signs = (1,)+rest
            vals = [0]*(n+1)
            for x,t in zip(xs,signs):
                vals[x] = t*L
            for x,row in zip(order,rows):
                v = sum(a*t for a,t in zip(row,signs))
                if abs(v) > L:
                    break
                vals[x] = v
            else:
                valid += 1
                s = sum(a*y for a,y in zip(weights,vals))
                q = sum(a*y*y for a,y in zip(weights,vals))
                num = (q << n)-s*s
                if num*bottom > top*L*L:
                    top, bottom = num, L*L
                    best = [Q(v,L) for v in vals]
    require(count == comb(n+1,d+1)*2**d, 'bases', n,d)
    v = Q(top,bottom << (2*n))
    require(best is not None and input_data(best,d)[1] == v, 'vertex', n,d,best)
    return best, v, count, valid
