"""Finite cross-check. Give the reference implementation the entire hidden table."""

from collections import Counter
from itertools import combinations, permutations

from .discover import back, invent, learn, separator


def reference(actions, ids):
    """Enumerate the generated permutation group, recording every first split."""
    group = {ids: 0}
    queue = [ids]
    first = {pair: None for pair in combinations(ids, 2)}
    unresolved = set(first)
    for p in queue:
        for g in actions.values():
            q = tuple(g[i] for i in p)
            if q in group:
                continue
            depth = group[p] + 1
            group[q] = depth
            queue.append(q)
            for i, j in tuple(unresolved):
                if (q[i] == i) != (q[j] == j):
                    first[i, j] = depth
                    unresolved.remove((i, j))
    orbit = {p[0] for p in group}
    return orbit, first


def census(n):
    ids = tuple(range(n))
    perms = list(permutations(ids))
    choices = perms
    if n == 6:
        choices = [p for p in perms if all(i != p[i] for i in ids)]
    counts = Counter()
    for a in choices:
        if n == 6 and any(a[a[i]] != i for i in ids):
            continue
        for b in choices:
            inverse = {"a": "A", "b": "B", "A": "a", "B": "b"}
            actions = {"a": a, "b": b, "A": tuple(a.index(i) for i in ids),
                       "B": tuple(b.index(i) for i in ids)}
            orbit, first = reference(actions, ids)
            if len(orbit) != n:
                counts["disconnected"] += 1
                continue

            def end(w):
                p = 0
                for button in w:
                    p = actions[button][p]
                return p

            model = learn(lambda w: end(w) == 0, inverse, limit=1000)
            locations = tuple(end(u) for u in model.names)
            if sorted(locations) != list(ids):
                raise AssertionError((actions, locations))
            for i, row in enumerate(model.edges):
                if any(locations[j] != actions[button][locations[i]] for button, j in row.items()):
                    raise AssertionError((actions, model))
            for i, j in combinations(ids, 2):
                expected = first[tuple(sorted((locations[i], locations[j])))]
                w = separator(model, i, j)
                if (None if w is None else len(w)) != expected:
                    raise AssertionError((actions, i, j, w, expected))
                if w is not None:
                    u, v = model.names[i], model.names[j]
                    if (end(u + w + back(u, inverse)) == 0) == (end(v + w + back(v, inverse)) == 0):
                        raise AssertionError((actions, i, j, w))
            best = min((d for d in first.values() if d is not None), default=0)
            if len(invent(model) or "") != best:
                raise AssertionError((actions, best))
            counts[best or "uniform"] += 1
    return counts


if __name__ == "__main__":
    for size in range(1, 7):
        print(size, dict(census(size)), flush=True)
