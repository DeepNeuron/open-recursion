"""Build fixed identification panels using only the discovered operation."""

from itertools import combinations, product


def probes(model):
    """Keep one pair of representatives for each observable column."""
    table = model.table
    ids = range(len(table))
    contexts = {}
    for i, j in product(ids, repeat=2):
        column = tuple(model.light[table[table[i][x]][j]] for x in ids)
        contexts.setdefault(
            column, (model.representatives[i], model.representatives[j])
        )
    return contexts


def minimum(model):
    choices = probes(model)
    n = len(model.table)
    # A column separates a subset of all unordered pairs. Cover every pair.
    pairs = list(combinations(range(n), 2))
    full = (1 << len(pairs)) - 1
    masks = {
        c: sum(1 << p for p, (i, j) in enumerate(pairs) if c[i] != c[j])
        for c in choices
    }
    tested = []
    for size in range(len(choices) + 1):
        tested.append(0)
        for columns in combinations(choices, size):
            tested[-1] += 1
            covered = 0
            for column in columns:
                covered |= masks[column]
            if covered == full:
                return tuple(choices[c] for c in columns), tested
    raise ValueError("indistinguishable codes")


def adaptive(model):
    """Minimax depth over subsets. Return a concrete decision tree."""
    from functools import cache

    choices = probes(model)

    @cache
    def search(states):
        if len(states) == 1:
            return 0, next(iter(states))
        best = None
        for column, probe in choices.items():
            yes = frozenset(i for i in states if column[i])
            if not yes or yes == states:
                continue
            a, left = search(states - yes)
            b, right = search(yes)
            height = 1 + max(a, b)
            if best is None or height < best[0]:
                best = (height, (probe, left, right))
        if best is None:
            raise ValueError("indistinguishable codes")
        return best

    return search(frozenset(range(len(model.table))))
