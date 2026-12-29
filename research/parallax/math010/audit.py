"""Reproduce PRE-3110 using only Python's standard library."""
from itertools import product
from fractions import Fraction as Q
import json

if __package__:
    from .separation import maximum, separate, require, levels, variance
else:
    from separation import maximum, separate, require, levels, variance


def witness(table, d):
    c, mu, k2 = separate(table,d)
    n = len(table)-1
    v = variance(table)
    require(k2 <= n*v, 'upper', table,d)
    return dict(n=n, d=d, variance=str(v), cost2=str(k2),
                table=list(map(str,table)), coefficients=list(map(str,c)),
                law={str(i):str(w) for i,w in enumerate(mu) if w})


def run():
    pairs = [(n,d) for n in range(2,14) for d in range(1,min(4,n)+1)]
    pairs += [(16,3),(17,4),(25,3),(27,3)]
    grids = []
    for n,d in pairs:
        table,v,count,valid = maximum(n,d)
        result = witness(table,d)
        require(Q(result['cost2']) == n*v, 'extremum', result)
        grids.append(dict(bases=count, feasible_nonconstant_bases=valid, **result))
    ternary = []
    for n in range(2,8):
        d = min(4,n)
        count = saved = 0
        for f in product((-1,0,1),repeat=n+1):
            if min(f) != -1 or max(f) != 1 or any(levels(f)[d+1:]):
                continue
            r = witness(f,d)
            count += 1
            saved += int(Q(r['cost2']) < n*Q(r['variance']))
        ternary.append(dict(n=n,d=d,tables=count,savings=saved))
    control = witness([Q(7-2*x,7)**3 for x in range(8)],3)
    require(Q(control['cost2']) < 7*Q(control['variance']), 'gap', control)
    ratios = [Q(g['cost2'])/g['d']**2 for g in grids]
    return dict(bases=sum(g['bases'] for g in grids), maximum_ratio=str(max(ratios)),
                above_one=sum(x > 1 for x in ratios), ternary=ternary,
                cubic=control, grids=grids)


if __name__ == '__main__':
    print(json.dumps(run(),indent=2))
