"""PRE-3106. Recompute fitted projections on the vertices, then take parity sums."""
from fractions import Fraction as F
from functools import cache
from itertools import product, permutations
import json
from math import comb, factorial, isqrt, prod
if __package__:
    from . import synthesis as s
else:
    import synthesis as s


def walsh(f):
    return tuple(sum(v*(-1)**((x & mask).bit_count()) for x, v in enumerate(f))
                 for mask in range(len(f)))


def pull(f, b):
    # Form the vertex map by doubling its list, independent of spectral transport.
    xs = [0]
    for v in b:
        xs += [x ^ v for x in xs]
    return tuple(f[x] for x in xs)


@cache
def vertex_optimum(f):
    D = max(t.bit_count() for t, v in enumerate(walsh(f)) if v)
    if not D:
        return 0, F(0)
    value = F(0)
    for groups in [(7,), (1, 6), (2, 5), (4, 3), (1, 2, 4)]:
        profile = [tuple((x & b).bit_count() for b in groups) for x in range(8)]
        classes = [[y for y in range(8) if profile[y] == u] for u in profile]
        weights = {}
        for t in range(1, 8):
            j = t.bit_count()
            a = profile[t]
            # Ordered orbit size obtained by counting masks times within-group orders.
            ordered = len(classes[t])*prod(factorial(k) for k in a)
            root = max(isqrt(factorial(j-1)*k*k*ordered//b.bit_count())
                       for b, k in zip(groups, a))
            weights[t] = F(root, (12*D)**(j-1))
        for flip in range(8):
            g = [F(sum(f[y ^ flip] for y in c), len(c)) for c in classes]
            spectrum = walsh(g)
            value = max(value, sum(weights[t]*spectrum[t]**2 for t in weights)/64)
    return D, value**2/(4*D**2)


def show(row):
    return {k: str(v) if isinstance(v, F) else list(v) if isinstance(v, tuple) else v
            for k, v in row.items()}


def run():
    bs = list(s.bases(3))
    if len(bs) != 28:
        raise ArithmeticError(bs)
    counts = dict(tables=0, basis_checks=0, improved=0, optimal=0, gaps=0, longest=0)
    witnesses = {}
    for f in product((-1, 1), repeat=8):
        a = walsh(f)
        if a != s.transform(f):
            raise ArithmeticError(f)
        d = max(t.bit_count() for t, v in enumerate(a) if v)
        M = max(F(sum((f[x]-f[x ^ i])**2 for x in range(8)), 32) for i in (1, 2, 4))
        opt = F(0)
        for b in bs:
            g = pull(f, b)
            if walsh(g) != s.transport(a, b):
                raise ArithmeticError(('transport', f, b))
            D, v = vertex_optimum(g)
            ell = max(map(int.bit_count, b))
            expected = v/ell if ell*D*D <= 4*d*d else None
            row = s.evaluate(a, b)
            if expected != (row and row['score']) or (row and row['score'] > M):
                raise ArithmeticError(('vertex', f, b, expected, row, M))
            if expected is not None:
                opt = max(opt, expected)
            counts['basis_checks'] += 1
        path = s.synthesize(f)
        for prev, nxt in zip(path, path[1:]):
            chosen = s.best(a, s.neighbors(prev['basis']))
            if chosen != nxt or nxt['score'] <= prev['score']:
                raise ArithmeticError(('replay', f, path))
        winner = s.best(a, bs)
        if winner['score'] != opt or not path[0]['score'] <= path[-1]['score'] <= opt:
            raise ArithmeticError(('optimum', f, opt, winner, path))
        counts['tables'] += 1
        counts['longest'] = max(counts['longest'], len(path)-1)
        counts['optimal' if path[-1]['score'] == opt else 'gaps'] += 1
        counts['improved'] += int(len(path) > 1)
        for label, flag in [('first_gain', len(path) > 1), ('first_gap', path[-1]['score'] < opt)]:
            if flag and label not in witnesses:
                witnesses[label] = dict(table=list(f), path=list(map(show, path)), best=show(winner))
    flat = tuple(a*b for a in (1, 1, 1, -1) for b in (1, 1, 1, -1))
    count = 0
    for b in s.bases(4):
        for cols in permutations(b):
            if set(map(abs, walsh(pull(flat, cols)))) != {4}:
                raise ArithmeticError(('flat', cols))
            count += 1
    envelope = sum(F(comb(4,j)*j, 12**(j-1)) for j in range(1,5))/15
    if count != 20160 or envelope > 6*F(7,12)**4 or not counts['improved']:
        raise ArithmeticError((count, envelope, counts))
    return dict(counts=counts, witnesses=witnesses, flat_bases=count, envelope=str(envelope))


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, sort_keys=True))
