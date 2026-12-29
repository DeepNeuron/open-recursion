"""Independent algorithms by the same author. Synthetic inputs only."""
from collections import Counter
from itertools import product
import json
import sys

WEIGHTS = ((1, 1, 1, 1), (9, 1, 1, 1), (1, 9, 1, 1),
           (1, 1, 9, 1), (1, 1, 1, 9))


def utility(row, weights):
    k, g, c, d = row
    x, y, z, w = weights
    return x*k + y*g - z*c - w*d


def witness_test(b, a):
    """Complete separating family only on the registered 0..2 grid."""
    return all(utility(b, w) > utility(a, w) for w in WEIGHTS)


def search(profiles, cap, limit):
    """Search whole prefixes from the top. Empty evidence means hold."""
    if not profiles:
        return 0
    return max(t for t in range(4) if t <= cap and
               all(max(p[:t], default=0) <= limit for p in profiles))


def rows():
    outcomes = list(product(range(3), repeat=4))
    for i, b in enumerate(outcomes):
        for j, a in enumerate(outcomes):
            yield f"pair {i} {j} {int(witness_test(b, a))}"
    profiles = list(product(range(3), repeat=3))
    for i, x in enumerate(profiles):
        for j, y in enumerate(profiles):
            for cap, limit in product(range(4), range(3)):
                v = search([x, y], cap, limit)
                yield f"share {i} {j} {cap} {limit} {v}"


def counts():
    tally = Counter((r.split()[0], r.split()[-1]) for r in rows())
    return {k: {v: c for (t, v), c in tally.items() if t == k}
            for k in ("pair", "share")}


if __name__ == "__main__":
    if sys.argv[1:] == ["--rows"]:
        for row in rows():
            print(row)
    else:
        print(json.dumps(counts(), sort_keys=True, indent=2))
