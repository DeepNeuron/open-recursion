"""PRE-9468. Exhaustive comparison of a direct dialogue search and profile tests."""
from itertools import combinations, product
import json

X = tuple(range(4))


def cuts(domain):
    """All unordered nontrivial splits with two survivors on each branch."""
    for n in range(2, len(domain) - 1):
        for left in combinations(domain, n):
            if domain[0] in left:
                yield left, tuple(x for x in domain if x not in left)


def rows(mask):
    return tuple(tuple((mask >> (4*x+y)) & 1 for y in X) for x in X)


def search(t, xs=X, ys=X):
    """A successful tree is a constructive protocol. Each prefix is a rectangle."""
    if len(xs) < 2 or len(ys) < 2:
        return False
    if all(t[x][y] == t[xs[0]][ys[0]] for x in xs for y in ys):
        return True
    for a, b in cuts(xs):
        if search(t, a, ys) and search(t, b, ys):
            return True
    for a, b in cuts(ys):
        if search(t, xs, a) and search(t, xs, b):
            return True
    return False


def simultaneous_masks():
    parts = [(X,), *cuts(X)]
    for left, right in product(parts, repeat=2):
        cells = [sum(1 << (4*x+y) for x in a for y in b)
                 for a, b in product(left, right)]
        for kept in product((False, True), repeat=len(cells)):
            yield sum(m for m, keep in zip(cells, kept) if keep)


def stable(lines):
    return all(lines.count(line) >= 2 for line in lines)


def ambiguous(t):
    return all(sum(t[x][b] == t[x][y] for b in X) >= 2 and
               sum(t[a][y] == t[x][y] for a in X) >= 2
               for x, y in product(X, repeat=2))


def audit():
    fixed = set(simultaneous_masks())
    counts = dict(output_only=0, dialogue=0, simultaneous=len(fixed))
    disagreements = []
    for mask in range(1 << 16):
        t = rows(mask)
        u, v = stable(t), stable(tuple(zip(*t)))
        output = ambiguous(t)
        found = search(t)
        counts["output_only"] += output
        counts["dialogue"] += found
        if (found != (output and (u or v))) or ((mask in fixed) != (u and v)):
            disagreements.append(mask)
    print(json.dumps(dict(tables=65536, classification=counts,
                          mismatches=disagreements), indent=2))
    if disagreements or counts != dict(output_only=512, dialogue=248, simultaneous=104):
        raise ValueError("PRE-9468 prediction failed")


if __name__ == "__main__":
    audit()
