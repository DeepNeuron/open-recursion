"""Exact ensemble moments, no finite-sample or Gaussian approximation."""
from fractions import Fraction as Q
from itertools import combinations
import json

# kind, first dyadic index, sign
PROFILES = [("null",0,0)]+[(kind,t,s) for t in range(1,9)
            for s in (-1,1) for kind in ("single","balanced")]
SIZES = tuple(2**i for i in range(11))+(3,7,13,31,65)
CUMULANTS = {"binary":-2,"sparse":1}
SCALES = tuple(range(1,9))


def echoes(profile):
    kind,j,s = profile
    if kind=="null":
        return []
    L = 2**(j-1)
    if kind=="single":
        return [(L,s)]
    if kind=="balanced":
        return [(L,s)]*2+[(2*L,-s)]*3+[(4*L,s)]
    raise ValueError("profile")


def moments(profile,law,n):
    """Start with 12n unit coefficients. Overlap replaces two by 1+s."""
    if n<=0:
        raise ValueError("positive block length required")
    v = fourth = 12*n
    for lag,s in echoes(profile):
        pairs = max(0,n-lag)
        v += 2*s*pairs
        fourth += ((1+s)**4-2)*pairs
    return Q(v,n), Q(CUMULANTS[law]*fourth,n*n)


def limit(profile):
    return 12+sum(2*s for _,s in echoes(profile))


def trace(profile):
    return tuple(moments(profile,"binary",2**t)[0] for t in SCALES)


def first(row):
    return next((i for i,v in enumerate(row,1) if v!=12),0)


def pairs(rows,labels):
    """Distances at each scale for every differently labelled pair."""
    for i,j in combinations(range(len(rows)),2):
        if labels[i]!=labels[j]:
            yield tuple(abs(a-b) for a,b in zip(rows[i],rows[j],strict=True))


def designs(dist,r):
    """Closed error boxes separate if some gap is strictly greater than 2r."""
    masks = {sum(1<<i for i,x in enumerate(d) if x>2*r) for d in dist}
    good = [m for m in range(256) if all(m&v for v in masks)]
    if not good:
        return dict(minimum=None,plans=[])
    cost = min(m.bit_count() for m in good)
    plans = [[t for t in SCALES if m & (1<<(t-1))]
             for m in good if m.bit_count()==cost]
    return dict(minimum=cost,plans=plans)


def report():
    rows = [trace(p) for p in PROFILES]
    labels = dict(limit=list(map(limit,PROFILES)),first=list(map(first,rows)),
                  profile=PROFILES)
    summary = {}
    for name,y in labels.items():
        dist = list(pairs(rows,y))
        summary[name] = dict(full_failure_radius=str(min(map(max,dist))/2),
                             last_failure_radius=str(min(d[-1] for d in dist)/2),
                             errors={str(r):designs(dist,r) for r in (Q(0),Q(1,4),Q(1,2))})
    profiles = [dict(profile=p,V=list(map(str,row)),first=first(row),limit=limit(p))
                for p,row in zip(PROFILES,rows,strict=True)]
    return dict(designs=summary,profiles=profiles)


if __name__=="__main__":
    print(json.dumps(report(),indent=2))
