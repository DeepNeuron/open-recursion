"""Recreate the deliberate three-way switch selection, independent of the policies."""
from functools import lru_cache
from itertools import combinations

from . import lab


def unique(routes, fees):
    """Bit-mask minimax, with None for an impossible or ambiguous opening."""
    masks = [sum(1 << int(i) for i in r) for r in routes]

    @lru_cache(None)
    def cost(s):
        if s.bit_count() < 2:
            return 0
        return min((p + max(cost(s & m), cost(s & ~m))
                    for p, m in zip(fees, masks, strict=True) if 0 < (s & m) < s),
                   default=float("inf"))

    full = 31
    options = [p + max(cost(full & m), cost(full & ~m))
               for p, m in zip(fees, masks, strict=True)]
    best = min(options)
    return options.index(best) if options.count(best) == 1 else None


def select(rig):
    routes = lab.RIGS[rig][2].split()
    wires = [(i, t) for i, s in enumerate(routes) for n in (1, 2)
             for c in combinations("01234", n)
             if (t := "".join(c)) not in routes and len(set(t) ^ set(s)) == 1]
    for attempt in range(200):
        def order(kind, seq):
            return sorted(seq, key=lambda x: lab.prior.digest(["PARALLAX-028-v1", rig, attempt, kind, x]))

        fees = order("sheet", range(1, 11))[:7]
        first = unique(routes, fees)
        if first is None:
            continue
        changes = [(i, x) for i in range(7) for x in range(1, 11) if x not in fees]
        for i, x in order("price", changes):
            edited = fees.copy()
            edited[i] = x
            second = unique(routes, edited)
            if second in (None, first):
                continue
            for j, t in order("wire", wires):
                changed = routes.copy()
                changed[j] = t
                if unique(changed, fees) not in (None, first, second):
                    return tuple(fees), (i, x), (j, t)
    raise ValueError("No switch triple found")


if __name__ == "__main__":
    for name in lab.RIGS:
        if select(name) != lab.PANEL[name]:
            raise ValueError(name)
        print(name, lab.PANEL[name])
