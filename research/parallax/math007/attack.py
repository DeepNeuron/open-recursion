"""Exploratory independent grid solver. No import from synthesis or audit."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations
import json
from math import lcm


def weak_compositions(n, k):
    for bars in combinations(range(k+n-1), n-1):
        stops = (-1,)+bars+(k+n-1,)
        yield tuple(j-i-1 for i, j in zip(stops, stops[1:]))


def run(n=4, k=12):
    if k % n:
        raise ValueError("uniform grid start required")
    size = 2**n
    masks = range(1, size)
    chars = [sum((1 << x) for x in range(size) if (x & s).bit_count() % 2)
             for s in masks]
    tables = defaultdict(list)
    # Bit x of the integer code indicates a negative value at vertex x.
    for code in range(1, 2**size-1):
        w = tuple((size-2*(code ^ c).bit_count())**2 for c in chars)
        tables[w].append(code)
    grid = list(weak_compositions(n, k))
    start = grid.index((k//n,)*n)
    steps = [[i for i, q in enumerate(grid) if sum(abs(x-y) for x, y in zip(p, q)) == 2]
             for p in grid]
    two = [sorted(set(nb).union(*(steps[j] for j in nb))) for nb in steps]
    loads = [tuple(sum(p[i] for i in range(n) if s & (1 << i)) for s in masks)
             for p in grid]
    result = {}
    for name in ('two', 'scale'):
        counts = dict(tables=0, spectra=len(tables), misses=0, plateau_misses=0,
                      local_points=0, strict_traps=0, closed_traps=0, two_step_traps=0)
        witnesses = {}
        worst = F(1)
        for w, codes in tables.items():
            d = max(s.bit_count() for s, a in zip(masks, w) if a)
            L = F(2) if name == 'two' else F(d*d*size*size, sum(w))
            h = L/k
            denominators = [h.denominator+j*h.numerator for j in range(k+1)]
            unit = lcm(*denominators)
            # Minimize residual covariance, using integer differences only.
            r = [unit*h.denominator//v for v in denominators]
            cost = [sum(a*r[t] for a, t in zip(w, ts)) for ts in loads]
            best = min(cost)
            top = cost.index(best)
            counts['tables'] += len(codes)

            def witness(j):
                return dict(negative_bits=codes[0], budget=str(L), local=list(grid[j]),
                            best=list(grid[top]), local_units=unit*sum(w)-cost[j],
                            best_units=unit*sum(w)-best, divisor=unit*size**2)

            def climb(allow_ties):
                i = start
                while True:
                    near = set(steps[i])
                    if allow_ties:
                        seen, front = {i}, [i]
                        while front:
                            for j in steps[front.pop()]:
                                near.add(j)
                                if cost[j] == cost[i] and j not in seen:
                                    seen.add(j)
                                    front.append(j)
                    j = min(near, key=lambda t: (cost[t], grid[t]))
                    if cost[j] >= cost[i]:
                        return i
                    i = j

            for field, ties in [('misses', False), ('plateau_misses', True)]:
                j = climb(ties)
                if cost[j] > best:
                    counts[field] += len(codes)
                    witnesses.setdefault(field, witness(j))

            for j, val in enumerate(cost):
                if any(cost[t] < val for t in steps[j]):
                    continue
                counts['local_points'] += 1
                # Check the finite price comparison for every active donor.
                slopes = [sum(a*r[t]**2 for a, t, s in zip(w, loads[j], masks)
                              if s & (1 << i)) for i in range(n)]
                if any(max(slopes) > (1+h)**2 * y for x, y in zip(grid[j], slopes) if x):
                    raise ArithmeticError(('price comparison', witness(j)))
                if val == best:
                    continue
                ratio = F(unit*sum(w)-val, unit*sum(w)-best)
                if ratio < worst:
                    worst = ratio
                    witnesses['worst'] = witness(j)
                if all(cost[t] >= val for t in two[j]):
                    counts['two_step_traps'] += 1
                    witnesses.setdefault('two_step', witness(j))
                if all(cost[t] > val for t in steps[j]):
                    counts['strict_traps'] += 1
                    witnesses.setdefault('strict', witness(j))
                seen, front = {j}, [j]
                while front:
                    for t in steps[front.pop()]:
                        if cost[t] == val and t not in seen:
                            seen.add(t)
                            front.append(t)
                if all(cost[t] >= val for z in seen for t in steps[z]):
                    counts['closed_traps'] += 1
                    witnesses.setdefault('closed', witness(j))
        result[name] = dict(counts=counts, worst_ratio=str(worst), witnesses=witnesses)
    return result


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, indent=2))
