"""Attack the all-(16,48,192) branch without the discovery implementation."""
from collections import Counter
from itertools import product
import json

SHAPES = tuple(product((2,3), range(1,7)))
HARD = (16,48,192)
TARGET = 448


def table():
    # Build synthetic rows by conjugating a diagonal map.
    for p,k in SHAPES:
        for b in range(9,25):
            def read(x,v):
                z = v+k*x**p
                return b*z-k*(x+x)**p
            yield ((p,k), (read(0,1),read(1,0),read(2,0)),read(3,1),read(32,1))


def matching(rows, mask, shapes):
    """At each local mask, can anything match? Can any match change T?"""
    possible = [t for h,obs,t,_ in rows if h in shapes and
                all(obs[i]==HARD[i] for i in range(3) if mask & (1<<i))]
    return bool(possible), any(t!=TARGET for t in possible)


def defeats(plan, local):
    return all(local[m][0] for m in plan) and any(local[m][1] for m in plan)


def run():
    rows = list(table())
    if len(set(r[3] for r in rows))!=192:
        raise ValueError("packed reading collision")
    known = [(2,4)]
    def cache(shapes):
        return [matching(rows,m,shapes) for m in range(8)]
    single = [cache([h]) for h in SHAPES]
    free = cache(SHAPES)
    fixed = cache(known)
    hist = {}
    for n in (1,2,3):
        counts = Counter()
        for plan in product(range(8),repeat=n):
            cost = sum(x.bit_count() for x in plan)
            for label,fool in (("known",defeats(plan,fixed)),
                               ("shared",any(defeats(plan,t) for t in single)),
                               ("independent",defeats(plan,free))):
                if not fool:
                    counts[label,cost]+=1
        hist[n] = {label:[counts[label,i] for i in range(3*n+1)]
                   for label in ("known","shared","independent")}
    return dict(packed_unique=len(set(r[3] for r in rows)), hard_certificates_by_cost=hist)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
