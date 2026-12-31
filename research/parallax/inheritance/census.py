"""Directly group histories by shared observations on a five-site ring."""
from itertools import combinations, product
from functools import lru_cache
import json
import sys

R = range(5)
GRID = tuple(product(R, repeat=2))


def sites(c, wide):
    return (c, (c+1) % 5) + (((c-1) % 5,) if wide else ())


def panel(wide):
    for c in GRID:
        for t in product(*(sites(i, wide) for i in c)):
            yield t, c, tuple(int(i != j) for i, j in zip(t, c))


def singles(wide, k):
    route = source = 0
    for marks in product(range(k), repeat=5):
        route += all(all(marks[i] != marks[c] for i in sites(c, wide) if i != c) for c in R)
        source += all(len(set(marks[i] for i in sites(c, wide))) == len(sites(c, wide)) for c in R)
    return [route, source]


@lru_cache(None)
def records(wide):
    out = {t: [] for t in GRID}
    for t, c, action in panel(wide):
        out[t].append((c, action))
    return out


def compatible(items, wide):
    book = {}
    for t in items:
        for c, action in records(wide)[t]:
            if book.setdefault(c, action) != action:
                return False
    return True


def rows():
    for size in range(1, 6):
        for items in combinations(GRID, size):
            yield (sum(1 << (5*i+j) for i, j in items),
                   int(compatible(items, False)), int(compatible(items, True)))


def search():
    # Fit eight marks from the 25 maximal wide rectangles, first cover
    # in lexicographic order. Break overlaps by the earliest rectangle.
    axes = [{i, (i+2) % 5} for i in R]
    rectangles = [set(product(a, b)) for a, b in product(axes, repeat=2)]

    def visit(remaining, n):
        if not remaining:
            return []
        if len(remaining) > 4*n:
            return None
        for rect in rectangles:
            if min(remaining) in rect:
                tail = visit(remaining-rect, n-1)
                if tail is not None:
                    return [rect]+tail

    cover = visit(set(GRID), 8)
    return {t: next(k for k, rect in enumerate(cover) if t in rect) for t in GRID}


def scheme(wide):
    if wide:
        return search()
    return {(i, j): (i+2*j) % 5 for i, j in GRID}


def summarize():
    sizes = [[0, 0] for _ in R]
    for mask, a, b in rows():
        pair = sizes[mask.bit_count()-1]
        pair[0] += a
        pair[1] += b
    return dict(narrow=[singles(False, k) for k in range(1, 6)],
                wide=[singles(True, k) for k in range(1, 6)],
                feasible_by_size=sizes,
                marks=[list(row.values()) for row in (scheme(False), scheme(True))])


if __name__ == "__main__":
    if sys.argv[1:] == ["rows"]:
        for row in rows():
            print(*row)
    else:
        print(json.dumps(summarize(), indent=2))
