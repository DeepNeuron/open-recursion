"""Exact panel and an independent check by vertex fibers."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
import json

if __package__:
    from . import orbits as o
else:
    import orbits as o


def check(ok, *case):
    if not ok:
        raise ArithmeticError(case)


def direct(f, variables):
    """Average by Hamming layer of the inferred signed products, without Walsh."""
    count, sums = Counter(), Counter()
    for x,v in enumerate(f):
        layer = 0
        for s,sign in variables:
            a = sign
            for j in range(x.bit_length()):
                if s & x & (1 << j):
                    a = -a
            layer += int(a < 0)
        count[layer] += 1
        sums[layer] += v
    return sum(Q(sums[j]**2,count[j]*len(f)) for j in count) - Q(sum(f),len(f))**2


def stars():
    masks = [1|16, 1|4, 8|32, 8|2]
    results = []
    for signs in product((1,-1), repeat=4):
        f = []
        for x in range(64):
            z = sum(a*o.character(x,s) for a,s in zip(signs,masks))
            f.append(48*z-z**3)  # S3(z/8) multiplied by 128
        check(max(map(abs,f)) <= 128, 'range', signs)
        c = o.spectrum(f)
        found = o.star_candidate(c,6)
        check(found and dict(found) == dict(zip(masks,signs)), 'recovery', signs)
        h = o.latent(c,found)
        v = o.energy(c)
        full = o.orbit(h,len(found))
        best, choice, count = o.best_disjoint(c,6)
        check(best < v == full, 'gap', signs, best, v, full)
        check(direct(f,found)*64**2 == full and direct(f,choice)*64**2 == best,
              'fibers', signs, choice)
        check(max(s.bit_count() for s in h) == 3, 'degree', signs)
        results.append((str(Q(v,(128*64)**2)),str(best/v),str(full/v),count))
    check(len(set(results)) == 1, 'sign dependence', results)
    variance, disjoint, latent, searches = results[0]
    return dict(plantings=len(results), variance=variance, disjoint=disjoint,
                latent=latent, partitions=sum(1 for _ in o.partitions(6)),
                partitions_with_signs=searches)


def triangles():
    i,j,k = 1,2,4
    def perm(a,b,s):
        return [o.swap(x,a,b,s) for x in range(8)]
    words = []
    for a,b in product((-1,1),repeat=2):
        c = -a*b
        u,v,w = perm(i,j,a),perm(j,k,b),perm(i,k,c)
        check(all(w[u[v[u[x]]]] == x ^ (i|k) for x in range(8)), 'word',a,b)
        words.append((u,v,w))
    check(o.gauge([i,j,k], [(i,j,1),(j,k,-1),(i,k,1)]) is None, 'cycle')
    counts = Counter()
    for f in product((-1,0,1),repeat=8):
        def err(p):
            return sum((y-f[p[x]])**2 for x,y in enumerate(f))
        loss = err([x ^ (i|k) for x in range(8)])
        check(loss == err(perm(i,k,1))+err(perm(i,k,-1)), 'parallel', f)
        counts['tables'] += 1
        for u,v,w in words:
            path = 2*err(u)+err(v)
            edge = err(w)
            check(loss <= edge+3*path <= 4*(edge+path), 'bound', f, u,v,w)
            counts['negative_loops'] += 1
            counts['ties_four_steps'] += int(loss == 4*(edge+path))
            counts['ties_improved'] += int(loss == edge+3*path)
            counts['positive_ties_improved'] += int(loss > 0 and loss == edge+3*path)
    return dict(counts,violations=0)


def run():
    return dict(stars=stars(), triangles=triangles())


if __name__ == '__main__':
    print(json.dumps(run(),indent=2))
