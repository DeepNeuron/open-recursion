"""Observable language, separation obligations and a practice-only team selector."""
from functools import lru_cache
from itertools import combinations, product

from . import panel as p

CLAUSES = tuple(map("".join, product("AOX", "123", "123")))
PROGRAMS = tuple(a+b for a, b in product(CLAUSES, repeat=2))
VALID = frozenset(PROGRAMS)


@lru_cache(None)
def conflicts(worlds):
    return tuple((u, v) for u, v in combinations(worlds, 2)
                 if p.legacy(u) == p.legacy(v) and p.label(u) != p.label(v))


def read(clause, bits):
    op, a, b = clause
    x, y = int(bits[int(a)-1]), int(bits[int(b)-1])
    return {"A": x & y, "O": x | y, "X": x ^ y}[op]


def emit(layout, program, w):
    if program not in VALID:
        raise ValueError("Invalid observable")
    i = 3*p.linked(w)
    return read(program[i:i+3], p.bits(w, layout.links))


@lru_cache(None)
def missed(layout, program, worlds):
    return tuple((u, v) for u, v in conflicts(worlds)
                 if emit(layout, program, u) == emit(layout, program, v))


def feedback(layout, program):
    pairs = missed(layout, program, p.PRACTICE)
    return tuple(sum(p.linked(u) == branch for u, _ in pairs) for branch in range(2))


def combine(layout, proposals):
    # Stable ties follow the frozen role order, separately for each branch.
    return "".join(min(proposals, key=lambda r: feedback(layout, r)[i])[3*i:3*i+3]
                   for i in range(2))


def outcomes(layout, program, worlds=p.WORLDS):
    groups = {}
    for w in worlds:
        key = p.legacy(w), emit(layout, program, w)
        groups.setdefault(key, []).append(w)
    return {w: p.label(w) if len({p.label(v) for v in group}) == 1 else "?"
            for group in groups.values() for w in group}
