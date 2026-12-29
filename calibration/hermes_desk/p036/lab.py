"""The verifier sees the full panel. A repair prompt sees only its allowed feedback."""
from functools import lru_cache
from itertools import product

from ..p034 import lab as language, panel

PAIRS = language.conflicts(panel.WORLDS)
CODES = language.PROGRAMS
LAYOUTS = panel.LAYOUTS
BRANCHES = tuple(panel.linked(u) for u, _ in PAIRS)


@lru_cache(None)
def failures(n, code):
    layout = LAYOUTS[n]
    return tuple(i for i, (u, v) in enumerate(PAIRS)
                 if language.emit(layout, code, u) == language.emit(layout, code, v))


@lru_cache(None)
def options(n, memory):
    """Each witness restricts only one of the two clauses."""
    out = []
    for branch in range(2):
        tests = [i for i in memory if BRANCHES[i] == branch]
        out.append(tuple(c for c in language.CLAUSES
                         if all(i not in failures(n, c+c) for i in tests)))
    if not all(out):
        raise ValueError("Empty version space")
    return tuple(out)


@lru_cache(None)
def remaining(n, memory):
    a, b = options(n, memory)
    return len(a)*len(b)


def add(memory, i):
    return tuple(sorted(set(memory) | {i}))


@lru_cache(None)
def witness(n, code, memory):
    """Reveal one missed pair. Prefer a maximal cut, then canonical pair order."""
    missed = failures(n, code)
    if not missed:
        raise ValueError("Already correct")
    return min(missed, key=lambda i: (remaining(n, add(memory, i)), i))


def describe(n, i):
    u, v = PAIRS[i]
    links = LAYOUTS[n].links
    return f"{panel.legacy(u)}: {panel.bits(u, links)} vs {panel.bits(v, links)}"


def inventory(n):
    """Enumerate the lesson sets that force every remaining program to pass."""
    perfect = sum(not failures(n, code) for code in CODES)
    lessons = [tuple(i for i, bit in enumerate(mask) if bit)
               for mask in product((False, True), repeat=len(PAIRS))]
    sufficient = [m for m in lessons if remaining(n, m) == perfect]
    minimum = min(map(len, sufficient))
    return dict(winners=perfect, minimum=minimum,
                certificates=[m for m in sufficient if len(m) == minimum])
