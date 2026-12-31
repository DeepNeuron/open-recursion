"""Optimistic necessary conditions on the tail of a cheaper frozen path."""
from collections import Counter
from itertools import combinations, combinations_with_replacement, product


def choices(gaps, wires, i):
    """Possible sets of necessary successes for a sole fresh program i.

    Gap g ends at read 196+g. Each rare even word is indexed by its
    unique zero coordinate. None means free credit in this relaxation.
    """
    g = gaps[i]
    outcomes = []
    for w in range(3):
        k = next((r for r in range(g, len(wires)) if wires[r] != w), None)
        if k is None:
            continue  # no observable departure from frozen history
        free = (k == 0)  # give away every success at read 196
        for site in range(3):
            if site == w:
                continue
            # Optimistically grant the last known zero at slot 195 for
            # every wire and ignore all nonfinal intervening programs.
            last = max((j for j in range(g) if wires[j] == site), default=-1)
            if not any(last < h <= k for j, h in enumerate(gaps) if j != i):
                free = True
        outcomes.append(None if free else (k, w))
    return set(combinations(outcomes, 3 if g == 0 else 2))


def survives(gaps, wires, extra):
    for selected in product(*(choices(gaps, wires, i) for i in range(len(gaps)))):
        # Group indistinguishable obligations at their first deviation.
        need = Counter(key for row in selected for key in row if key is not None)
        for (k, _), required in need.items():
            later = sum(g > k for g in gaps)
            if extra or (later <= 2 and required > later):
                break
        else:
            return True
    return False


def suffix_count(extra):
    # If one program has an extra execution, grant it free success.
    # Only 197 read slots remain. Otherwise the cap permits 199.
    n, size = (4, 2) if extra else (5, 4)
    return sum(survives(gaps, (0,) + rest, extra)
               for gaps in combinations_with_replacement(range(size), n)
               for rest in product(range(3), repeat=size-1))
