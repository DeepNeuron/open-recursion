"""PRE-3107. Independent real-space checks use only vertex values and edges."""
from fractions import Fraction as F
from itertools import combinations, product
import json
from random import Random
if __package__:
    from . import synthesis as s
else:
    import synthesis as s


def check(flag, *context):
    if not flag:
        raise ArithmeticError(context)


def dot(a, b):
    return F(sum(x*y for x, y in zip(a, b, strict=True)), len(a))


def derivative(f, i):
    return tuple(F(x-f[j ^ (1 << i)], 2) for j, x in enumerate(f))


def hard(f, spec):
    # Average out selected raw coordinates with successive midpoint operations.
    n = spec.n
    hits = {}
    for k in (1, 2):
        for cols in combinations(range(n), k):
            mean = f
            for i in cols:
                mean = tuple(F(x+mean[j ^ (1 << i)], 2) for j, x in enumerate(mean))
            diff = tuple(x-y for x, y in zip(f, mean))
            mask = sum(1 << i for i in cols)
            hits[mask] = dot(diff, diff)
            check(hits[mask] == spec.hit(mask), 'hard', f, mask)
    first = max(range(n), key=lambda i: hits[1 << i])
    greedy = max((1 << first | 1 << j for j in range(n) if j != first), key=hits.get)
    g, opt = spec.cover(2)
    check(greedy == g and hits[opt] == max(hits.values()), 'cover', f)
    return g, opt, hits[g], hits[opt]


def check_filter(f, model, path, optimum, M):
    p, L, V = path[-1], model.L, model.spec.V
    g = model.residual(p)
    edges = [derivative(g, i) for i in range(len(p))]
    prob = [F(k, 12) for k in p]
    diff = tuple(x-y for x, y in zip(f, g))
    for x, delta in enumerate(diff):
        check(abs(g[x]) <= 1 and delta == L*sum(z*row[x] for z, row in zip(prob, edges)),
              'resolvent', f, L, p, x)
    mg = [dot(row, row) for row in edges]
    avg = sum(x*y for x, y in zip(mg, prob))
    upper = dot(diff, diff)+L*max(mg)
    J = model.score(p)
    check(J == dot(f, diff) and upper-J == L*(max(mg)-avg), 'gap', f, L, p)
    check(all(model.score(a) < model.score(b) for a, b in zip(path, path[1:])),
          'ascent', f, L)
    check(0 < J <= optimum <= upper and optimum < V, 'sandwich', f, L, p)
    check(optimum*V <= M*L*(V-optimum), 'influence', f, L)
    return upper


def run():
    rng = Random(3107)
    output = {}
    for n, cases in [(3, product((-1, 1), repeat=8)),
                     (4, (tuple(rng.choices((-1, 1), k=16)) for _ in range(512)))]:
        grid = list(s.allocations(n))
        check(len(grid) == (91 if n == 3 else 455) == len(set(grid)), 'grid', n)
        rows = {name: dict(gains=0, misses=0, closed=0, moves=0)
                for name in ('two', 'scale')}
        panel = dict(budgets=rows, constants=0, cases=0, hard_misses=0, witnesses={})
        out = panel['witnesses']
        for f in cases:
            panel['cases'] += 1
            spec = s.Spectrum(f)
            V = dot(f, f)-F(sum(f), len(f))**2
            check(spec.V == V, 'variance', f)
            if V == 0:
                panel['constants'] += 1
                continue
            derivatives = [derivative(f, i) for i in range(n)]
            M = max(dot(row, row) for row in derivatives)
            g, opt, gh, oh = hard(f, spec)
            if gh < oh:
                panel['hard_misses'] += 1
                out.setdefault('hard', dict(table=list(f), greedy=g, best=opt,
                                            scores=[str(gh), str(oh)]))
            for name, L in [('two', F(2)), ('scale', spec.d**2/V)]:
                row = rows[name]
                model = s.Filter(spec, L)
                path = model.search()
                best = model.best(grid)
                first, last, high = map(model.score, (path[0], path[-1], best))
                upper = check_filter(f, model, path, high, M)
                if name == 'two':
                    check(oh/2 <= high <= oh, 'hard-soft', f)
                row['moves'] = max(row['moves'], len(path)-1)
                row['closed'] += int(last == upper)
                for key, flag in [('gains', first < last), ('misses', last < high)]:
                    if flag:
                        row[key] += 1
                        out.setdefault(name+'_'+key, dict(table=list(f), L=str(L),
                            path=[list(p) for p in path], best=list(best),
                            scores=list(map(str, (first, last, high, upper)))))
        output[str(n)] = panel
    check(sum(r['gains'] for p in output.values() for r in p['budgets'].values()) > 0,
          'no improvements')
    return output


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, indent=2))
