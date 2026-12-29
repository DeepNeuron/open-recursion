"""Exact, standard-library replication and extension of the exploratory notebook."""
from fractions import Fraction as F
from itertools import product
import json
from math import comb, ceil


def endpoint(word, h, erase=False):
    """Coordinates (physical x/sqrt(3), physical y/sqrt(3), physical z)."""
    x, y, z = F(0), F(0), F(1)
    for j, letter in enumerate(word):
        if erase and j == 2:
            x = y = F(0)
        if letter == 'A':
            x, z = (x+z)/2, (z-3*x)/2
        elif letter == 'B':
            x, y = -h*y, h*x
        else:
            raise ValueError(word)
    return x, y, z


def features(v, shear):
    x, y, z = v
    a, b, c = shear
    x, y = x+a*y+b*z, y+c*z
    return [x*x, y*y, z*z, 2*x*y, 2*x*z, 2*y*z]


def eliminate(rows):
    # Augment with unit shell values. Only feature columns may pivot.
    data = [r+[F(1)] for r in rows]
    rank = 0
    for col in range(6):
        idx = next((i for i in range(rank, len(data)) if data[i][col]), None)
        if idx is None:
            continue
        data[rank], data[idx] = data[idx], data[rank]
        pivot = data[rank]
        data[rank] = [v/pivot[col] for v in pivot]
        for i, row in enumerate(data):
            if i != rank and row[col]:
                data[i] = [x-row[col]*v for x, v in zip(row, data[rank])]
        rank += 1
    return rank, [r[-1] for r in data[:rank]]


def rotations():
    base = ['', 'A', 'AA', 'AB', 'AAB']
    grouped = ['A'*i+'B'*j for i in range(6) for j in range(4)]
    fits = checks = 0
    for h in (-1, 1):
        probes = [(''.join(t), endpoint(t, h)) for j in range(4, 9)
                  for t in product('AB', repeat=j)]
        for shear in product((-1, 0, 1), repeat=3):
            rows = [features(endpoint(w, h), shear) for w in base]
            rank, theta = eliminate(rows+[features(endpoint('ABA', h), shear)])
            erased = features(endpoint('ABA', h, True), shear)
            ranks = (eliminate([features(endpoint(w, h), shear) for w in grouped])[0],
                     eliminate(rows)[0], rank, eliminate(rows+[erased])[0])
            if ranks != (5, 5, 6, 5):
                raise ArithmeticError((h, shear, ranks))
            fits += 1
            for w, v in probes:
                if sum(a*b for a, b in zip(theta, features(v, shear))) != 1:
                    raise ArithmeticError((h, shear, w))
                checks += 1
    return dict(fits=fits, held_out=checks, rank_failures=0)


def sine_num(r, n, k):
    """Numerator of sin(k arcsin(r/n)), denominator n**k, for positive odd k."""
    return sum((-1)**(j//2)*comb(k, j)*r**j*(n*n-r*r)**((k-j)//2)
               for j in range(1, k+1, 2))


def recurrence(r, n, k):
    a, b = -r, r
    for j in range(3, k+1, 2):
        a, b = b, 2*(n*n-2*r*r)*b - a*(n*n if j == 3 else n**4)
    return b


def convolution(l, n, k):
    # l = 2**number of seed bits. Omit one positive copy.
    m = n//2
    left = [comb(m, j)*(l-1)**(m-j) for j in range(m+1)]
    right = [comb(m-1, j)*(l-1)**(m-1-j) for j in range(m)]
    w = {r: 0 for r in range(1-m, m+1)}
    for i, x in enumerate(left):
        for j, y in enumerate(right):
            w[i-j] += x*y
    f = {r: sine_num(r, n, k) for r in range(-m, m+1)}
    v = d = e = 0
    for r, count in w.items():
        u, z = f[r], f[r-1]
        v += count*((l-1)*u*u+z*z)
        d += count*(u-z)
        e += count*(u-z)**2
    return (F(v, l**n*n**(2*k)), n*(l-1)*F(d, l**n*n**k)**2,
            F(e, 2*l**n*n**(2*k)))


def walk(l, n, k):
    # Independent paired transition and final-pair enumeration.
    # Project F onto the centered, two-valued seed to obtain additive mass.
    w = {0: 1}
    for _ in range(n//2-1):
        new = {}
        for r, c in w.items():
            for step, mult in [(-1, l-1), (0, 1+(l-1)**2), (1, l-1)]:
                new[r+step] = new.get(r+step, 0)+c*mult
        w = new
    f = {r: recurrence(r, n, k) for r in range(-n//2, n//2+1)}
    sq = cross = edge = mean = 0
    for r, count in w.items():
        for minus, mult in enumerate([l-1, 1]):
            # Two directed edges change the positive indicator for a fixed bit.
            edge += 2*count*mult*(f[r+minus]-f[r+minus-1])**2
            for plus, mult2 in enumerate([l-1, 1]):
                y = f[r+minus-plus]
                c = count*mult*mult2
                mean += c*y
                sq += c*y*y
                cross += c*y*(l*plus-1)
    if mean:
        raise ArithmeticError((l, n, k, mean))
    den = l**n*n**(2*k)
    return F(sq, den), F(n*cross**2, (l-1)*den*l**n), F(edge, 4*den)


def run():
    controls = rotations()
    cases = []
    for r, k in product(range(1, 6), (11, 17)):
        l = 2**r
        V, M = F(4*(l-1), l*l), F(2, l)
        n = 2*ceil(3*k*k*V/2)
        v, a, i = convolution(l, n, k)
        other = walk(l, n, k)
        if (v, a, i) != other or not (F(1, 25) <= v <= F(1, 10)
                                      and F(85, 100)*v <= a <= v
                                      and 0 < i <= k*k*M/(n*n)):
            raise ArithmeticError((r, k, n, v, a, i, other))
        cases.append(dict(bits=r, k=k, copies=n, variance=str(v),
                          additive=str(a), influence=str(i)))
    return dict(rotations=controls, cases=cases, disagreements=0, bound_failures=0)


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, sort_keys=True))
