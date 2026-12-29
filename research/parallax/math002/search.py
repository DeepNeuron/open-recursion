"""PRE-3102. All comparisons use integers. Run with Python 3.12."""
from fractions import Fraction
from itertools import combinations, product
import json
from math import comb, lcm, prod

if __package__:
    from .oracle import spectrum
else:
    from oracle import spectrum


def edges(n, values, symmetric=False):
    """Independent vertex evaluator. Mixed forward differences give degree."""
    N = 1 << n
    a = list(values)
    d = 0
    if symmetric:
        weights = [comb(n, k) for k in range(n+1)]
        total = sum(w*t for w, t in zip(weights, a))
        squares = sum(w*t*t for w, t in zip(weights, a))
        edgesum = sum(comb(n-1, k)*(a[k]-a[k+1])**2 for k in range(n))
        inf = (edgesum*(N//2),)*n
        for k in range(1, n+1):
            a = [y-x for x, y in zip(a, a[1:])]
            if not any(a):
                break
            d = k
    else:
        total = sum(a)
        squares = sum(t*t for t in a)
        inf = tuple((N//2)*sum((values[x]-values[x ^ (1 << j)])**2
                               for x in range(N) if not (x >> j & 1))
                    for j in range(n))
        for j in range(n):
            for x in range(N):
                if x >> j & 1:
                    a[x] -= a[x ^ (1 << j)]
        d = max((s.bit_count() for s, t in enumerate(a) if t), default=0)
    return d, N*squares-total**2, inf


def quadratics():
    indices = [i for i in range(1, 16) if i.bit_count() <= 2]
    basis = [[(-1)**((s & x).bit_count()) for s in indices] for x in range(16)]
    for c in product((-1, 0, 1), repeat=len(indices)):
        if not any(c):
            continue
        vals = [sum(v*w for v, w in zip(row, c)) for row in basis]
        lo, hi = min(vals), max(vals)
        yield [2*x-lo-hi for x in vals], hi-lo


def cubic_grid(n):
    # Lagrange at four nodes. First sign +1 fixes the overall sign.
    # Emit both signs, including for a constant or rejected grid.
    # The numerator polynomial is checked at every integer weight.
    order = list(dict.fromkeys([0, n, 1, n-1, n//2, *range(n+1)]))
    for nodes in combinations(range(n+1), 4):
        ds = [prod(i-j for j in nodes if j != i) for i in nodes]
        den = lcm(*ds)
        basis = []
        for i, di in zip(nodes, ds):
            p, q, r = (x for x in nodes if x != i)
            c = den//di
            basis.append((c, -c*(p+q+r), c*(p*q+p*r+q*r), -c*p*q*r))
        for signs in product((-1, 1), repeat=3):
            # All four Lagrange basis polynomials sum to one.
            a = b = c = 0
            e = den
            for sign, (u, v, w, z) in zip(signs, basis[1:]):
                if sign < 0:
                    a -= 2*u
                    b -= 2*v
                    c -= 2*w
                    e -= 2*z
            if a == b == c == 0:
                yield 'constant', den
                yield 'constant', den
                continue
            for k in order:
                if abs(((a*k+b)*k+c)*k+e) > den:
                    yield 'outside', den
                    yield 'outside', den
                    break
            else:
                values = [((a*k+b)*k+c)*k+e for k in range(n+1)]
                if [values[k] for k in nodes] != [den*s for s in (1, *signs)]:
                    raise ArithmeticError((nodes, signs))
                yield values, den
                yield [-x for x in values], den


def evaluate(n, cases, symmetric=False):
    counts = dict(attempted=0, eligible=0, constant=0, outside=0, ties=0, violations=0)
    best = {}
    for values, den in cases:
        counts['attempted'] += 1
        if isinstance(values, str):
            counts[values] += 1
            continue
        if max(map(abs, values)) > den:
            raise ArithmeticError(('domain', n, values, den))
        d, v, inf = edges(n, values, symmetric)
        other = spectrum(n, values, symmetric)
        if (d, v, inf) != other:
            raise ArithmeticError((n, values, den, (d, v, inf), other))
        if not v:
            counts['constant'] += 1
            continue
        counts['eligible'] += 1
        scale = (den << n)**2
        ratio = Fraction(d*d*max(inf)*scale, v*v)
        counts['ties'] += ratio == 1
        counts['violations'] += ratio < 1
        if d not in best or ratio < best[d][0]:
            best[d] = (ratio, dict(ratio=str(ratio), values=list(values), denominator=den,
                                   variance=str(Fraction(v, scale)),
                                   max_influence=str(Fraction(max(inf), scale))))
    return dict(n=n, **counts, minimum=str(min(t[0] for t in best.values())),
                by_degree={str(d): t[1] for d, t in best.items()})


def run():
    result = {}
    for family, alphabet, stop in [('sign', (-1, 1), 4), ('ternary', (-1, 0, 1), 3)]:
        for n in range(1, stop+1):
            rows = ((v, 1) for v in product(alphabet, repeat=1 << n))
            result[f'{family}-{n}'] = evaluate(n, rows)
    result['quadratic-4'] = evaluate(4, quadratics())
    for n in (16, 32, 64):
        result[f'cubic-{n}'] = evaluate(n, cubic_grid(n), True)
    return result


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, indent=2))
