"""Exploratory stress test. Drop the assumption of exactly one omission."""
from collections import defaultdict
from functools import cache
from itertools import combinations


def subsets(menu):
    for size in range(len(menu) + 1):
        yield from map("".join, combinations(menu, size))


def decode(menu, read):
    """read(marked) returns the number of marked rows retained in this menu."""
    if len(menu) in (2, 3):
        bits = [read(item) for item in menu]
    elif len(menu) == 4:
        a, b, c, d = menu
        ab, bc, acd = read(a+b), read(b+c), read(a+c+d)
        if any(type(x) is not int for x in (ab, bc, acd)):
            raise ValueError("non-integer report")
        abc, last = divmod(ab + bc + acd, 2)
        bits = [abc - bc, ab + bc - abc, abc - ab, last]
    else:
        raise ValueError("expected two to four types")
    if any(type(x) is not int or x not in (0, 1) for x in bits):
        raise ValueError("no fixed subset explains the counts")
    return "".join(x for x, keep in zip(menu, bits) if keep)


def minimax(menu):
    """Separate search over all adaptive subset-count queries on one menu."""
    candidates = tuple(subsets(menu))

    @cache
    def depth(remaining):
        if len(remaining) == 1:
            return 0
        best = len(menu)  # Singleton queries always suffice.
        for probe in candidates:
            cells = defaultdict(list)
            for possible in remaining:
                cells[len(set(possible) & set(probe))].append(possible)
            if len(cells) > 1:
                best = min(best, 1 + max(depth(tuple(c)) for c in cells.values()))
        return best

    return depth(candidates)


def audit():
    costs = {m: minimax(m) for m in ("AB", "ABC", "ABCD")}
    for menu, bound in costs.items():
        for hidden in subsets(menu):
            queries = []

            def read(marked):
                queries.append(marked)
                return sum(x in hidden for x in marked)

            assert decode(menu, read) == hidden and len(queries) == bound
    return costs, 6*costs["AB"] + 4*costs["ABC"] + costs["ABCD"]


if __name__ == "__main__":
    print(audit())
