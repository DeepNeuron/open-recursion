"""Design a suite from old apparatus tables alone. No samples or rival law."""
from collections import deque
from fractions import Fraction
from itertools import product


def dual(rows):
    """Minimum-norm right inverse for count rows normalized by their sum."""
    n = len(rows)
    if (not n or not rows[0] or any(len(r) != len(rows[0]) or sum(r) <= 0
                                    or min(r) < 0 for r in rows)):
        raise ValueError("invalid calibration")
    gram = [[Fraction(sum(u*v for u, v in zip(r, s))) for s in rows]
            + [Fraction(sum(r) if i == j else 0) for j in range(n)]
            for i, r in enumerate(rows)]
    for k in range(n):
        pivot = next((i for i in range(k, n) if gram[i][k]), None)
        if pivot is None:
            raise ValueError("dependent calibration rows")
        gram[pivot], gram[k] = gram[k], gram[pivot]
        gram[k] = [x / gram[k][k] for x in gram[k]]
        for i in range(n):
            if i != k:
                gram[i] = [x - gram[i][k]*y for x, y in zip(gram[i], gram[k])]
    return tuple(tuple(sum(x*r[n+i] for x, r in zip(col, gram))
                       for col in zip(*rows)) for i in range(n))


def closure(colors, buttons, n):
    """Start at length one. Prepending a letter pulls the final colors back."""
    if set(colors) != set(range(n)) or not buttons:
        raise ValueError("missing color or control")
    if any(len(k) != 1 or len(move) != len(colors)
           or any(i not in range(len(colors)) for i in move)
           for k, move in buttons.items()):
        raise ValueError("invalid action table")
    queue = deque([("", tuple(colors))])
    seen = set()
    shortest = {}
    while queue:
        word, ends = queue.popleft()
        for k, move in sorted(buttons.items()):
            child = tuple(ends[i] for i in move)
            if child in seen:
                continue
            seen.add(child)
            new = k + word
            possible = set(zip(colors, child))
            mask = sum(1 << (i*n+j) for i, j in product(range(n), repeat=2)
                       if (i, j) not in possible)
            shortest.setdefault(mask, new)
            queue.append((new, child))
    return len(seen), shortest


def optimum(words):
    """One cheapest word per mask suffices. Total cost, then count, then names."""
    best = {0: (0, 0, ())}
    full = 0
    for mask, word in words.items():
        full |= mask
        for done, (cost, count, plan) in tuple(best.items()):
            after = done | mask
            candidate = cost + len(word), count + 1, tuple(sorted((*plan, word)))
            if after not in best or candidate < best[after]:
                best[after] = candidate
    return full, best[full][2]


def invent(colors, buttons, rows):
    decoder = dual(rows)
    size, words = closure(colors, buttons, len(rows))
    full, suite = optimum(words)
    return dict(colorings=size, suite=suite, cost=sum(map(len, suite)),
                excluded=full, single=words.get(full) if full else None,
                masks={w: m for m, w in words.items() if w in suite},
                decoder=decoder)


def readout(mask, decoder):
    """Map a raw ordered pair of sensor outcomes to a signed score."""
    n, width = len(decoder), len(decoder[0])
    missing = [(i, j) for i, j in product(range(n), repeat=2)
               if mask & (1 << (n*i+j))]
    return tuple(sum(decoder[i][u] * decoder[j][v] for i, j in missing)
                 for u, v in product(range(width), repeat=2))
