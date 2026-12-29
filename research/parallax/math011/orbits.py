"""Signed comparison, loop tests and exact orbit projection on small cubes."""
from fractions import Fraction as Q
from math import comb


def character(x, mask):
    return 1 - 2*((x & mask).bit_count() % 2)


def swap(x, i, j, sign):
    """i and j are distinct one-hot masks. -1 exchanges and negates."""
    return x if character(x, i | j) == sign else x ^ (i | j)


def gauge(vertices, edges):
    """Propagate relative signs. Return None on a negative cycle."""
    graph = {v: [] for v in vertices}
    for i, j, sign in edges:
        if sign not in (-1, 1):
            raise ValueError("invalid sign")
        graph[i].append((j, sign))
        graph[j].append((i, sign))
    phase = {}
    for root in graph:
        if root in phase:
            continue
        phase[root] = 1
        stack = [root]
        while stack:
            i = stack.pop()
            for j, sign in graph[i]:
                proposed = sign*phase[i]
                if j not in phase:
                    phase[j] = proposed
                    stack.append(j)
                elif phase[j] != proposed:
                    return None
    return phase


def spectrum(values):
    """Unnormalized Walsh coefficients indexed by subset mask."""
    a = list(values)
    if len(a) < 2 or len(a) & (len(a)-1):
        raise ValueError("expected a sign cube")
    step = 1
    while step < len(a):
        for base in range(0, len(a), 2*step):
            for i in range(base, base+step):
                x, y = a[i], a[i+step]
                a[i], a[i+step] = x+y, x-y
        step *= 2
    return {s:v for s,v in enumerate(a) if s and v}


def star_candidate(coeff, n):
    """Infer disjoint star components from the nonzero pair support.

    Each returned variable can overlap others at its center. A leaf
    belongs to only one mask. Signs are recovered in a common frame.
    """
    if any(not 0 < s < 1 << n for s in coeff):
        raise ValueError("mask outside cube")
    pairs = sorted(s for s,v in coeff.items() if s.bit_count() == 2 and v)
    if not pairs:
        return None
    edges = [(s & -s, s ^ (s & -s), 1 if coeff[s] > 0 else -1) for s in pairs]
    bits = [1 << i for i in range(n)]
    phase = gauge(bits, edges)
    if phase is None:
        return None
    degree = {b:sum(bool(b&s) for s in pairs) for b in bits}
    if any(min(degree[i],degree[j]) != 1 for i,j,_ in edges):
        return None
    return [(i | j, phase[i]*phase[j]) for i,j,_ in edges]


def latent(coeff, variables):
    """Condition on independent products with private bits, then calibrate."""
    pivots = []
    for r,(mask,sign) in enumerate(variables):
        private = mask
        for j,(other,_) in enumerate(variables):
            if j != r:
                private &= ~other
        if private <= 0 or sign not in (-1,1):
            raise ValueError("need signed masks with private bits")
        pivots.append(private & -private)
    out = {}
    for s,value in coeff.items():
        source = code = 0
        sign = 1
        for j,pivot in enumerate(pivots):
            if pivot & s:
                mask, orientation = variables[j]
                source ^= mask
                sign *= orientation
                code |= 1 << j
        if source == s and code and value:
            out[code] = sign*value
    return out


def energy(coeff):
    return sum(v*v for v in coeff.values())


def orbit(coeff, m, flips=0):
    """Squared mass after one full symmetric orbit average, in input units."""
    levels = {}
    for s,v in coeff.items():
        j = s.bit_count()
        levels[j] = levels.get(j,0) + character(flips,s)*v
    return sum((Q(v*v,comb(m,j)) for j,v in levels.items()), Q(0))


def partitions(n):
    """Every set partition exactly once, with blocks encoded as masks."""
    if n == 0:
        yield ()
        return
    b = 1 << (n-1)
    for parts in partitions(n-1):
        yield parts+(b,)
        for j,p in enumerate(parts):
            yield parts[:j]+(p | b,)+parts[j+1:]


def best_disjoint(coeff, n):
    best, choice, count = -1, None, 0
    for parts in partitions(n):
        g = latent(coeff, [(s,1) for s in parts])
        for flips in range(1 << len(parts)):
            score = orbit(g,len(parts),flips)
            count += 1
            if score > best:
                best, choice = score, [(s,character(flips,1 << j))
                                       for j,s in enumerate(parts)]
    return best, choice, count
