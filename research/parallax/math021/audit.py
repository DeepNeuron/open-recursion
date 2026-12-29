"""Exact integer and rational checks of reversible transport, Python 3.12."""
from fractions import Fraction as Q
from itertools import combinations, permutations
import json


def fwht(values):
    """Unnormalized transform. Input list is left untouched."""
    v = list(values)
    k = 1
    while k < len(v):
        for i in range(0, len(v), 2*k):
            for j in range(i, i+k):
                a, b = v[j], v[j+k]
                v[j], v[j+k] = a+b, a-b
        k *= 2
    return v


def choice(x, h):
    """Nodes in heap order starting at bit zero. Zero chooses the left."""
    v = 0
    path = 0
    for _ in range(h):
        path |= 1 << v
        v = 2*v+1+((x >> v) & 1)
    return v, path | (1 << v)


def value(x, h):
    n = 2**h
    y = 0
    for leaf in range(n-1, 2*n-1):
        v = leaf
        run = 0
        while v:
            parent = (v-1)//2
            if (x >> parent) & 1 != v-(2*parent+1):
                break
            run += 1
            v = parent
        y += (run + (run == h)) * (-1 if x >> leaf & 1 else 1)
    return y


def word(x, h, letters):
    for letter in letters:
        x ^= 1 if letter == 'A' else 1 << choice(x, h)[0]
    return x


def formula(h):
    # All energies here use the unnormalized numerator.
    n = 2**h
    maximum = 3-Q(2, n)
    return dict(height=h, variance=str(Q(3*n-2, n*n)),
                max_influence=str(maximum/n**2),
                hit=str(Q(2*h+1, n**2)),
                B=str(Q((h+1)**2, n*n)),
                alternating=str(Q(2*h*h+2, n*n)),
                B_over_budget=str((h+1)/maximum),
                B_over_variance=str(Q((h+1)**2, 3*n-2)))


def direct(h):
    n = 2**h
    sites = 2*n-1
    size = 1 << sites
    xs = range(size)
    table = [value(x, h) for x in xs]
    assert sum(table) == 0 and max(map(abs, table)) == n
    raw = fwht(table)
    weights = {s: Q(z*z, size**2) for s, z in enumerate(raw) if z}
    assert max(s.bit_count() for s in weights) == h+1
    var = sum(weights.values())
    assert var == 3*n-2
    influences = [sum(w for s, w in weights.items() if (s >> j) & 1) for j in range(sites)]
    for j, influence in enumerate(influences):
        level = (j+1).bit_length()-1
        expect = 3-Q(1, 2**level) if level < h else 3-Q(2, n)
        assert influence == expect, (h, j, influence)
    reads = {choice(x, h)[1] for x in xs}
    assert len(reads) == n
    hit = sum(w*sum(bool(s & q) for q in reads) for s, w in weights.items())/n
    assert hit == 2*h+1

    scores = {}
    for letters in ['B']+sorted(set(''.join(w) for w in permutations('AABB'))):
        k = 1 if letters == 'B' else 2
        endpoint = [word(x, h, letters) for x in xs]
        assert len(set(endpoint)) == size
        assert all((x ^ y) & (n-1) == 0 for x, y in enumerate(endpoint))
        score = Q(sum((table[x]-table[y])**2 for x, y in enumerate(endpoint)), 4*size)
        expected = ((h+1)**2 if k == 1 else
                    2*h*h+2 if letters in ('ABAB', 'BABA') else 0)
        assert score == expected, (h, letters, score)
        scores[letters] = str(score/n**2)
    # For fixed masks the transform evaluated at mask F is autocorrelation.
    corr = fwht([v*v for v in raw])
    fixed = []
    for j in range(h+2):
        for subset in combinations(range(sites), j):
            flip = sum(1 << i for i in subset)
            fixed.append((var-Q(corr[flip], size**2))/2)
    return dict(**formula(h), inputs=size, masks=len(weights), words=scores,
                fixed_checked=len(fixed), best_fixed=str(max(fixed)/n**2),
                B_over_best_fixed=str((h+1)**2/max(fixed)))


def single_path(h):
    """A leaf sees h independent matches, numbered from bottom to top."""
    n = 2**h
    values = []
    for mismatches in range(n):
        values.append((mismatches & -mismatches).bit_length()-1 if mismatches else h+1)
    spectrum = fwht(values)
    weights = [Q(a*a, n*n) for a in spectrum]
    variance = sum(weights)
    assert variance == 3-Q(2, n)
    for i in range(h):
        # Each control at height i+1 contributes on 2^(i+1) leaves.
        row = 2**(i+1)*sum(w for s, w in enumerate(weights) if s >> i & 1)
        assert row == 3-Q(2**(i+1), n)
    # For one leaf the first touched ancestor determines replay probability.
    assert sum(w*2**s.bit_length() for s, w in enumerate(weights)) == 2*h+1
    assert sum(spectrum) == n*(h+1)
    assert sum(v*(-1 if s >> (h-1) else 1) for s, v in enumerate(spectrum)) == n*(h-1)
    return formula(h)


def run():
    return dict(full=[direct(i) for i in (1, 2, 3)],
                single_path=[single_path(i) for i in range(1, 13)],
                formula_only=[formula(i) for i in (16, 32, 64, 128)])


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, indent=2))
