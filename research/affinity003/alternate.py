"""Independent bounded strategy search using a residual adjacency matrix."""
from functools import cache
from itertools import combinations


@cache
def supported(rows):
    """Remove edges that cannot participate in a full assignment."""
    out = [0]*4

    def extend(i, used, path):
        if i == 4:
            for j, bit in enumerate(path):
                out[j] |= bit
            return
        available = rows[i] & ~used
        while available:
            choice = available & -available
            extend(i+1, used | choice, path + (choice,))
            available ^= choice

    extend(0, 0, ())
    return tuple(out)


@cache
def wins(rows, k, budget):
    if all(any(mask & ~goal == 0 for mask in rows)
           for goal in range(16) if goal.bit_count() == k):
        return True
    if budget == 0:
        return False
    for i, mask in enumerate(rows):
        if mask.bit_count() < 2:
            continue
        for bit in (1, 2, 4, 8):
            if bit & mask:
                forced = rows[:i] + (bit,) + rows[i+1:]
                if not wins(supported(forced), k, budget-1):
                    break
        else:
            return True
    return False


@cache
def fixed(rows, k, probes):
    if not probes:
        return wins(rows, k, 0)
    i, *rest = probes
    return all(fixed(supported(rows[:i] + (b,) + rows[i+1:]), k, tuple(rest))
               for b in (1, 2, 4, 8) if b & rows[i])


@cache
def depths(rows, k):
    adaptive = next(d for d in range(4) if wins(rows, k, d))
    batch = next(d for d in range(4) if any(fixed(rows, k, group)
                 for group in combinations(range(4), d)))
    return adaptive, batch
