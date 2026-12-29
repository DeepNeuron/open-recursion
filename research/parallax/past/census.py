"""Finite exact prediction. Each table entry holds (output, next state)."""
from collections import Counter, deque
from itertools import combinations, product
import json


def refine(table, view):
    """Start with the free view. Return class IDs after each strict refinement."""
    if not table or not table[0] or len(view) != len(table):
        raise ValueError("need one view per state and at least one action")
    if any(len(row) != len(table[0]) or any(not 0 <= t < len(table) for _, t in row)
           for row in table):
        raise ValueError("require total rectangular transition table")

    def labels(rows):
        ids = {}
        return tuple(ids.setdefault(key, len(ids)) for key in rows)

    levels = [labels(view)]
    while True:
        prior = levels[-1]
        current = labels((v, tuple((y, prior[j]) for y, j in row))
                         for v, row in zip(view, table, strict=True))
        if current == prior:
            return levels
        levels.append(current)


def pack(view, classes):
    """Reuse label zero, one, ... independently within each observed view."""
    codes = {}
    memory = []
    for v, c in zip(view, classes, strict=True):
        book = codes.setdefault(v, {})
        memory.append(book.setdefault(c, len(book)))
    return tuple(memory)


def witness(table, i, j):
    """Product graph BFS. Constant free view in the registered census."""
    todo = deque([(i, j, ())])
    seen = {(i, j)}
    while todo:
        s, t, prefix = todo.popleft()
        for a in range(len(table[0])):
            y, u = table[s][a]
            z, v = table[t][a]
            if y != z:
                return prefix + (a,)
            if (u, v) not in seen:
                seen.add((u, v))
                todo.append((u, v, prefix + (a,)))
    return None


def replay(table, s, word):
    outputs = []
    for a in word:
        y, s = table[s][a]
        outputs.append(y)
    return outputs


def census():
    joint, distances, errors = Counter(), Counter(), []
    for flat in product(tuple(product(range(2), range(3))), repeat=6):
        table = (flat[:2], flat[2:4], flat[4:])
        levels = refine(table, (0, 0, 0))
        now = len(set(levels[min(1, len(levels)-1)]))
        ongoing = len(set(levels[-1]))
        joint[now, ongoing] += 1
        for i, j in combinations(range(3), 2):
            word = witness(table, i, j)
            length = None if word is None else len(word)
            distances[str(length) if word else 'equivalent'] += 1
            depth = next((k for k, ids in enumerate(levels) if ids[i] != ids[j]), None)
            if (depth != length or
                (word and (replay(table, i, word) == replay(table, j, word) or
                           any(replay(table, i, w) != replay(table, j, w)
                               for n in range(length) for w in product((0, 1), repeat=n))))):
                errors.append((flat, i, j, depth, word))
    return dict(tables=sum(joint.values()), pairs=sum(distances.values()),
                joint={f'{x}->{y}': n for (x, y), n in joint.items()},
                gap=sum(n for (x, y), n in joint.items() if x < y),
                distances=dict(distances), errors=errors)


if __name__ == '__main__':
    print(json.dumps(census(), indent=2, sort_keys=True))
