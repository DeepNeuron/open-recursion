"""Independent search by lab partitions and a finite teaching audit."""
from collections import Counter
from itertools import combinations, permutations, product
import json

from . import panel as p


def read(text):
    head, *lines = [line.split() for line in text.splitlines()]
    return {p.SITES.index(name): tuple(int(r[col] == "hot") for r in lines)
            for col, name in enumerate(head[1:], 1)}


def split(table, root, cols):
    return [[j for j in cols if len({table[j][w] for w in range(4)
                                     if table[root][w] == y}) == 2] for y in range(2)]


def search(table):
    # Rows are in display order. No access to names other than column headers.
    return [(j, a, b) for j in table if sum(table[j]) == 2
            for a, b in product(*split(table, j, table))]


def solver(card):
    options = search(read(card.display()))
    return next((t for t in options if t[0] == card.favorite), options[0])


def census():
    counts = Counter()
    for rows in combinations(product(range(2), repeat=3), 4):
        table = dict(enumerate(zip(*rows)))
        wins = set(search(table))
        brute = set()
        for a, b, c in product(range(3), repeat=3):
            if len({(r[a], r[c if r[a] else b]) for r in rows}) == 4:
                brute.add((a, b, c))
        if wins != brute:
            raise ValueError("branch mismatch")
        counts[len({t[0] for t in wins})] += 1
    return dict(sorted(counts.items()))


def signatures(card):
    table = read(card.display())
    root, cold, hot = search(table)[0]

    def counts(indices, action):
        return sorted((sum(table[j][w] for w in indices), j == action) for j in range(3))

    return [counts(range(4), root), *(counts([w for w in range(4) if table[root][w] == y], j)
                                     for y, j in enumerate((cold, hot)))]


def fits(rule, signature):
    # First-stage rankings of 1/2/3 and second-stage rankings of 0/1/2.
    for stage, options in enumerate(signature):
        rank = rule[int(stage > 0)]
        best = max(rank.index(n) for n, _ in options)
        if [flag for n, flag in options if rank.index(n) == best] != [True]:
            return False
    return True


def teaching():
    a, b = map(signatures, p.DEMOS)
    rev = [sorted(((2 if i else 4) - n, flag) for n, flag in options)
           for i, options in enumerate((a[0], a[2], a[1]))]
    tests = list(map(signatures, p.TESTS[:6]))
    rules = set(product(permutations((1, 2, 3)), permutations((0, 1, 2))))
    result = {}
    for label, seen in [("blank", []), ("A", [a]), ("B", [b]), ("AB", [a, b]),
                        ("mirror", [rev]), ("A+mirror", [a, rev])]:
        remaining = [r for r in rules if all(fits(r, s) for s in seen)]
        result[label] = [len(remaining), sum(all(fits(r, s) for s in tests) for r in remaining)]
    return result


def audit():
    for c in p.DEMOS + p.TESTS:
        if sorted(search(read(c.display()))) != c.wins():
            raise ValueError("public solver mismatch")
    strict = p.TESTS[:6]
    fixed = max(sum(t in c.wins() for c in strict) for t in p.TREES)
    demos = {t for c in p.DEMOS for t in c.wins()}
    memory = sum(bool(set(c.wins()) & demos) for c in strict)
    seen = {tuple(sorted(c.matrix)) for c in p.DEMOS}
    if any(tuple(sorted(c.matrix)) in seen for c in p.TESTS):
        raise ValueError("demonstration reused")
    return dict(roots=census(), teaching=teaching(), fixed_best=fixed,
                oracle_demo_copy=memory, public=sum(solver(c) in c.wins() for c in p.TESTS))


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
