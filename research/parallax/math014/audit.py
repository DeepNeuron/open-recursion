"""PRE-3114. Exact finite comparisons. No floating-point eigenvalues."""
from fractions import Fraction as Q
from itertools import combinations, product
import json

if __package__:
    from .collective import pairs, select
else:
    from collective import pairs, select


def psd3(a, b, c, x, y, z):
    # Diagonal a,b,c. Off-diagonals x=01, y=02, z=12.
    det = a*b*c + 2*x*y*z - a*z*z - b*y*y - c*x*x
    return min(a, b, c, a*b-x*x, a*c-y*y, b*c-z*z, det) >= 0, det == 0


def frames():
    counts = [0, 0]
    proper = [0, 0]
    nonzero = 0
    for data in product((0, 1), repeat=12):
        p = sum(data)
        if not p:
            continue
        nonzero += 1
        rows = data[:4], data[4:8], data[8:]
        a, b, c = map(sum, rows)
        x, y, z = (sum(u*v for u, v in zip(i, j)) for i, j in combinations(rows, 2))
        cols = sorted(map(sum, zip(*rows)), reverse=True)
        k = max(a, b, c)
        t, s = sum(cols[:k]), sum(cols[:2*k])
        # lambda_1 <= t and lambda_3 >= p-s.
        tests = [psd3(t-a, t-b, t-c, -x, -y, -z),
                 psd3(a-p+s, b-p+s, c-p+s, x, y, z)]
        for j, (ok, tight) in enumerate(tests):
            assert ok, (data, j)
            counts[j] += tight
            proper[j] += int(tight and (t, s)[j] < p)
        assert a*a+b*b+c*c+2*(x*x+y*y+z*z) <= p*t, data
    assert proper[0] > 0
    return dict(nonzero=nonzero, ties=counts, ties_below_total=proper)


def fixed(graph, chosen):
    return sum(w for (i, j), w in graph.items() if (i in chosen) != (j in chosen))


def walsh_check(graph):
    values = [sum((-1)**(x[i]+x[j]) for i, j in graph)
              for x in product((0, 1), repeat=4)]
    for mask in range(16):
        inds = tuple(i for i in range(4) if mask >> i & 1)
        num = sum(v*(-1)**sum(x[i] for i in inds)
                  for x, v in zip(product((0, 1), repeat=4), values))
        assert num == 16*int(inds in graph), (graph, mask)


def subsets(n, k):
    return [s for r in range(k+1) for s in combinations(range(n), r)]


def policies():
    options = [[b for b in subsets(4, 2) if b and i not in b] for i in range(4)]
    count = nonzero = exact = 0
    low = Q(1)
    for incidence in product((0, 1), repeat=6):
        graph = {e: 1 for e, yes in zip(combinations(range(4), 2), incidence) if yes}
        if not graph:
            continue
        walsh_check(graph)
        best = max(fixed(graph, b) for b in subsets(4, 2))
        for choices in product(*options):
            policy = dict(enumerate(choices))
            atoms = list(pairs(graph, policy))
            top, result, mass, won = select(policy, atoms, 2)
            votes = [sum(int((min(i, j), max(i, j)) in graph and j in choices[i])
                         for i in range(4)) for j in range(4)]
            assert sum(votes) == len(atoms) and mass == sum(sorted(votes)[-2:])
            assert set(result) <= set(top)
            assert 4*won >= mass and won <= fixed(graph, result) <= best, (graph, choices)
            count += 1
            if mass:
                nonzero += 1
                low = min(low, Q(won, mass))
                exact += int(4*won == mass)
    return dict(cases=count, positive=nonzero, quarter_ties=exact, min_ratio=str(low))


def complete(n):
    graph = dict.fromkeys(combinations(range(n), 2), 1)
    menu = {i: set(range(n))-{i} for i in range(n)}
    atoms = list(pairs(graph, menu))
    _, result, mass, won = select(menu, atoms, n-1)
    total = n*(n-1)
    assert len(atoms) == total and mass == (n-1)**2
    best = max(fixed(graph, b) for b in subsets(n, n-1))
    assert best == n*n//4 and max(fixed(graph, b) for b in menu.values()) == n-1
    assert 4*won >= mass and fixed(graph, result) == won
    return dict(n=n, best=str(Q(best, total)), extracted=str(Q(won, total)))


def heavy(k):
    length = 2*k**3
    graph = {(i, i+1): k*k if i == 0 else 1 for i in range(0, length+2, 2)}
    menu = {i: ({i ^ 1} if i < 2 else {0, i ^ 1}) for i in range(length+2)}
    total = 2*sum(graph.values())
    table = [[0]*len(menu) for _ in menu]
    for (u, v), w in graph.items():
        for i, j in ((u, v), (v, u)):
            for c, labels in menu.items():
                if i not in labels and j in labels:
                    table[i][c] += w
    assert sum(row[i] for i, row in enumerate(table)) == total
    col = max(map(sum, zip(*table)))
    assert col == k*k+1
    frob = sum(x*x for row in table for x in row)
    hub = sum(x*x for x in table[1])
    upper = Q(frob, hub)
    assert upper == 1+Q(k**4+length, (length+1)*k**4)
    return dict(k=k, max_column=str(Q(col, total)), stable_rank_upper=str(upper))


def audit():
    return dict(frames=frames(), policies=policies(), complete=[complete(n) for n in range(3, 11)],
                heavy=[heavy(k) for k in (2, 3, 4)], discrepancies=0)


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
