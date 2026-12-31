"""Supplement. Separate a revisable plan menu from unrestricted discretion."""
from itertools import product
from collections import Counter
import json


def menu(t):
    # Retain every plan closed in a surviving set, including plans that
    # lead to a stage where the planner will have fewer options.
    viable = {0, 1}
    while True:
        choices = {s: {p for p in range(2)
                       if set(t[6*s+3*p:6*s+3*p+3]) <= viable} for s in viable}
        nxt = {s for s in viable if choices[s]}
        if nxt == viable:
            return choices
        viable = nxt


def unrestricted(t):
    # Direct closure under every plan and branch, with no filtering.
    if 2 in t[:6]:
        return False
    return 1 not in t[:6] or 2 not in t[6:]


def check():
    sizes = Counter()
    free = 0
    for t in product(range(3), repeat=12):
        choices = menu(t)
        n = len(choices.get(0, ()))
        sizes[n] += 1
        if unrestricted(t):
            assert n == 2
            free += 1
    # Both stages internally viable, or the start viable in isolation.
    both = (27**2 - 19**2)**2
    only_start = (27**2 - 26**2) * 19**2
    assert sizes[1] + sizes[2] == both + only_start
    assert free == 2**12 + (3**6 - 2**6)
    print(json.dumps(dict(available_at_start=sizes, all_switches=free,
                          both_stages=both, only_start=only_start,
                          later_filter_needed=sizes[2]-free), indent=2, sort_keys=True))


if __name__ == "__main__":
    check()
