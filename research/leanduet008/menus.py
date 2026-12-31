"""Supplement to PRE-9468. Enumerate compatible task menus in two ways."""
from itertools import combinations, product
import json

from audit import X, cuts, rows, search


def maximal(chosen, candidates, seen, neighbors):
    """Bron–Kerbosch with pivoting. Yield maximal cliques without duplicates."""
    if not candidates and not seen:
        yield frozenset(chosen)
        return
    pivot = max(candidates | seen, key=lambda k: len(neighbors[k] & candidates))
    for key in sorted(candidates - neighbors[pivot]):
        linked = neighbors[key]
        yield from maximal(chosen | {key}, candidates & linked, seen & linked, neighbors)
        candidates.remove(key)
        seen.add(key)


def plans():
    # An informative public message must split four types into two pairs.
    # For each branch the other speaker may choose a different pair split.
    for left, top, bottom in product(cuts(X), repeat=3):
        for reverse in (False, True):
            blocks = [sum(1 << (4*y+x if reverse else 4*x+y)
                          for x, y in product(a, b))
                      for a, replies in zip(left, (top, bottom)) for b in replies]
            yield tuple(sorted(blocks))


def tasks(blocks):
    return frozenset(sum(t for t, keep in zip(blocks, bits) if keep)
                     for bits in product((0, 1), repeat=4))


def joint(ts):
    return tuple(tuple(tuple(t[x][y] for t in ts) for y in X) for x in X)


def main():
    families = {tasks(plan) for plan in plans()}
    tables = {key: rows(key) for key in set().union(*families)}
    if len(tables) != 248 or not all(search(t) for t in tables.values()):
        raise ValueError("individual coverage mismatch")
    neighbors = {k: set() for k in tables}
    for a, b in combinations(tables, 2):
        if search(joint([tables[a], tables[b]])):
            neighbors[a].add(b)
            neighbors[b].add(a)
    cliques = set(maximal(set(), set(tables), set(), neighbors))
    if cliques != families or not all(search(joint([tables[k] for k in c])) for c in cliques):
        raise ValueError("pairwise and joint menus disagree")
    print(json.dumps(dict(individually_feasible=len(tables),
                          unordered_distinct_pairs=len(tables)*(len(tables)-1)//2,
                          feasible_pairs=sum(map(len, neighbors.values()))//2,
                          maximal_menus=len(cliques), sizes=sorted(set(map(len, cliques)))),
                     indent=2))


if __name__ == "__main__":
    main()
