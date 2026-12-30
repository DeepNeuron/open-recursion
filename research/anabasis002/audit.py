"""Independent algorithm: pull each test back along writes until stable.

Use the two source-level generating permutations, not the graph traversal.
No imports from the learner, no classification by number of enabled slots.
"""
from itertools import product


def audit():
    states = list(product((0, 1), repeat=4))
    index = {s: sum(b * 2**i for i, b in enumerate(s)) for s in states}
    edges = [(index[a,b,c,d], index[y]) for a,b,c,d in states
             for y in ((c,a,b,d), (b,a,c,d))]
    today = {t for t in range(65536)
             if all(((t >> x) ^ (t >> y)) & 1 == 0 for x, y in edges)}

    def preimages(t, values):
        for i in range(4):
            for v in values:
                yield sum(((t >> index[s[:i] + (v,) + s[i+1:]]) & 1) << index[s]
                          for s in states)

    def refine(current, values):
        return {t for t in current if all(q in current for q in preimages(t, values))}

    def stable(values):
        current = today
        while (smaller := refine(current, values)) != current:
            current = smaller
        return current

    # Translated writes commute with each generator. Check this on tuples.
    for s in states:
        for perm in ((1, 2, 0, 3), (1, 0, 2, 3)):
            def act(x):
                return tuple(x[perm.index(i)] for i in range(4))
            for i, v in product(range(4), (0, 1)):
                j = perm[i]
                if act(s[:i] + (v,) + s[i+1:]) != act(s)[:j] + (v,) + act(s)[j+1:]:
                    raise ValueError("noncommuting translated input")
    return dict(today=today, one_add=refine(today, (1,)), add=stable((1,)),
                write=stable((0, 1)), translated=today)
