"""Second calculation. Build from diagonal dynamics, branch on actual D values."""
from itertools import combinations, product
from collections import Counter
import json


def local(gain,passive):
    for k,p in product(range(1,7),range(2,5)):
        def pullback(x,v):
            return gain*(v+k*x**p)-k*(x+x)**p
        if pullback(1,0)==passive:
            yield ((p,k),pullback(2,0),pullback(3,1))


def assignments():
    return tuple(product(local(20,48),local(28,72),local(32,96)))


def partition(w):
    return frozenset(frozenset(i for i,a in enumerate(w) if a[0]==h)
                     for h,_,_ in w)


def trees(space,available,answer):
    """Enumerate reduced deterministic trees. Stop when the answer is forced."""
    if len({answer(w) for w in space})==1:
        yield (0,)*len(space)
        return
    for i in sorted(available):
        values = sorted({w[i][1] for w in space})
        branches = []
        for v in values:
            child = [w for w in space if w[i][1]==v]
            branches.append(list(trees(child,available-{i},answer)))
        for subs in product(*branches):
            yield tuple(1+depth for sub in subs for depth in sub)


def brute_force():
    """Exploratory cross-check. Visit every triple without singleton pruning."""
    table = {}
    for b in range(17,33):
        masks = {}
        for j,(p,k) in enumerate(product((2,3,4),range(1,7))):
            c = b*k-k*2**p
            masks[c] = masks.get(c,0) | (1<<j)
        table[b] = tuple(masks.items())
    total = pairwise = global_fit = 0
    traps = []
    for x,y,z in combinations(table,3):
        for (a,i),(b,j),(c,k) in product(table[x],table[y],table[z]):
            total+=1
            if i&j and j&k and i&k:
                pairwise+=1
                if i&j&k:
                    global_fit+=1
                else:
                    traps.append(((x,a),(y,b),(z,c)))
    return dict(total=total,pairwise=pairwise,global_fit=global_fit,traps=traps)


def report():
    space = assignments()
    out = {}
    for name,fn in (("partition",partition),("coordinates",lambda w: tuple(a[0] for a in w)),
                    ("target",lambda w: tuple(a[2] for a in w))):
        costs = Counter(tuple(sorted(depths)) for depths in trees(space,{0,1,2},fn))
        best = min((max(c),sum(c)) for c in costs)
        out[name] = dict(trees=sum(costs.values()),worst=best[0],
                         uniform_mean=best[1]/len(space),
                         depth_profiles=[(c,n) for c,n in sorted(costs.items())])
    out["exploratory"] = brute_force()
    return out


if __name__=="__main__":
    print(json.dumps(report(),indent=2))
