"""Rebuild each block from independent microscopic sources and exact moments."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
import json

LAWS = {"binary": {-1:Q(1,2),1:Q(1,2)},
        "sparse": {-2:Q(1,8),0:Q(3,4),2:Q(1,8)}}


def sources(profile,n):
    """Histogram of integer weights after summing all microscopic steps."""
    kind,j,s = profile
    lag = 2**(j-1) if j else 0
    shifts = {"null":[0]*6,"single":[s*lag]+[0]*5,
              "balanced":[s*lag,s*lag,-2*s*lag,-2*s*lag,-2*s*lag,4*s*lag]}[kind]
    weights = Counter()
    for delay in shifts:
        stream = Counter(range(n))
        for i in range(n):
            if delay:
                stream[i-abs(delay)]+=1 if delay>0 else -1
            else:
                stream[n+i]+=1
        weights.update(stream.values())
    return weights


def direct(hist,law,n):
    # Independent centered variables. Expand E[S^4] by singles and pairs.
    e2,e4 = [sum(p*x**k for x,p in LAWS[law].items()) for k in (2,4)]
    var = sum(count*w*w*e2 for w,count in hist.items())
    fourth = sum(count*w**4*e4 for w,count in hist.items())
    for w,count in hist.items():
        fourth += 3*count*(count-1)*w**4*e2**2
        for v,other in hist.items():
            if v<w:
                fourth += 6*w*w*v*v*count*other*e2**2
    return var/n,(fourth-3*var**2)/(n*n)


def check_moments(closed):
    checks = 0
    for p,n in product(closed.PROFILES,closed.SIZES):
        counts = sources(p,n)
        for law in LAWS:
            ans = direct(counts,law,n)
            if ans!=closed.moments(p,law,n):
                raise ValueError((p,law,n,ans))
            checks+=1
    return checks


def alternative_rows():
    """Regenerate labels without using the moment formula or its order."""
    for j in range(9):
        cases = [("null",0,0)] if j==0 else [
            (kind,j,s) for kind in ("balanced","single") for s in (-1,1)]
        for p in cases:
            row = [direct(sources(p,2**t),"sparse",2**t)[0] for t in range(1,9)]
            yield p,row,(12+2*p[2] if p[0]=="single" else 12)


def check_designs(reference):
    data=list(alternative_rows())
    checked = 0
    for name,get in (("limit",lambda w:w[2]),("first",lambda w:w[0][1]),
                     ("profile",lambda w:w[0])):
        for r in (Q(0),Q(1,4),Q(1,2)):
            rivals=[(x[1],y[1]) for x,y in combinations(data,2) if get(x)!=get(y)]
            valid=[]
            for size in range(9):
                for plan in combinations(range(8),size):
                    checked+=1
                    if not any(all(max(a[i],b[i])-r <= min(a[i],b[i])+r for i in plan)
                               for a,b in rivals):
                        valid.append([i+1 for i in plan])
            best=[] if not valid else [t for t in valid if len(t)==len(valid[0])]
            expected=reference[name]["errors"][str(r)]
            if sorted(best)!=sorted(expected["plans"]):
                raise ValueError((name,r,best,expected))
    return checked


if __name__=="__main__":
    from . import scale
    print(json.dumps(dict(moments=check_moments(scale),
                          plans=check_designs(scale.report()["designs"]))))
