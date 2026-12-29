"""Finite inverse problem. Passive rows give sets of possible coordinates."""
from collections import Counter
from itertools import combinations, product
import json

from .panel import ROWS, PAIRS, TRIALS, options

SHAPES = tuple(product(range(2,5),range(1,7)))
INDICES = (0,1,2)
PLANS = tuple(t for n in range(4) for t in combinations(INDICES,n))


def response(b,h,x,v):
    p,k = h
    return b*v + (b-2**p)*k*x**p


def feasible(rows):
    return set.intersection(*(set(options(*row)) for row in rows))


def worlds(rows=ROWS):
    """Try all 18^3 assignments without assuming a number of clusters."""
    return [w for w in product(SHAPES,repeat=len(rows))
            if all(response(b,h,1,0)==c for (b,c),h in zip(rows,w,strict=True))]


def edges(w):
    return tuple(int(w[i]==w[j]) for i,j in PAIRS)


def read(w,plan=INDICES):
    return tuple(response(ROWS[i][0],w[i],2,0) for i in plan)


def targets(w):
    return tuple(response(b,h,3,1) for (b,_),h in zip(ROWS,w,strict=True))


def certificates(world,space,key):
    """Subsets forcing this answer, with no unnecessary probe."""
    good = []
    for plan in PLANS:
        if any(set(t)<=set(plan) for t in good):
            continue
        if all(key(other)==key(world) or read(other,plan)!=read(world,plan)
               for other in space):
            good.append(plan)
    return good


def radius():
    def err(h):
        return max(abs(response(b,h,1,0)-c) for b,c in ROWS)
    best = min(map(err,SHAPES))
    return dict(catalog=best,winners=[h for h in SHAPES if err(h)==best],
                arbitrary_witness=[4*b-36 for b,_ in ROWS])


def triangles():
    """Exploratory census of distinct passive triples at distinct gains."""
    groups = {}
    for b,h in product(range(17,33),SHAPES):
        groups.setdefault((b,response(b,h,1,0)),set()).add(h)
    # A singleton in a pairwise compatible triangle forces a global match.
    ambiguous = [r for r,g in groups.items() if len(g)>1]
    traps = []
    for triple in combinations(ambiguous,3):
        if len({r[0] for r in triple})!=3:
            continue
        a,b,c = (groups[r] for r in triple)
        if a&b and a&c and b&c and not a&b&c:
            traps.append(triple)
    counts = Counter(b for b,_ in groups)
    total = sum(counts[i]*counts[j]*counts[k] for i,j,k in combinations(counts,3))
    return dict(distinct_records=len(groups),distinct_triples=total,
                ambiguous_records=len(ambiguous),traps=traps)


def report():
    space = worlds()
    items = []
    for w in space:
        plans = {name:certificates(w,space,fn) for name,fn in
                 (("partition",edges),("coordinates",lambda t:t),("target",targets))}
        items.append(dict(shapes=w,D=read(w),edges=edges(w),target=targets(w),minimal=plans))
    return dict(common=[sorted(feasible(t)) for t in TRIALS],
                radius=radius(),worlds=items,exploratory=triangles())


if __name__=="__main__":
    print(json.dumps(report(),indent=2))
