"""Exact structural costs on the frozen PARALLAX-036 program language."""
from collections import Counter
from functools import lru_cache

from ..p036 import lab


@lru_cache(None)
def alternatives(layout):
    return tuple((code, frozenset(lab.failures(layout, code))) for code in lab.CODES)


@lru_cache(None)
def distance(layout, start):
    """Minimum symbol substitutions for first, first without loss, and all."""
    if start not in lab.language.VALID or not lab.failures(layout, start):
        raise ValueError("Expected an incorrect opening")
    first = lab.witness(layout, start, ())
    old = set(lab.failures(layout, start))
    local = preserve = full = len(start) + 1
    for code, errors in alternatives(layout):
        if first in errors:
            continue
        edits = sum(x != y for x, y in zip(start, code, strict=True))
        local = min(local, edits)
        if errors <= old:
            preserve = min(preserve, edits)
        if not errors:
            full = min(full, edits)
    if full > len(start):
        raise ValueError("No complete solution")
    return local, preserve, full


def census():
    """Each (layout, invalid opening) once. No model or seat weighting."""
    counts = Counter(distance(i, code) for i in range(len(lab.LAYOUTS))
                     for code, failures in alternatives(i) if failures)
    return dict(invalid=sum(counts.values()),
                preserve_premium=sum(n for (d, p, _), n in counts.items() if p > d),
                full_premium=sum(n for (_, p, f), n in counts.items() if f > p),
                histogram=[[d, p, f, n] for (d, p, f), n in sorted(counts.items())])
