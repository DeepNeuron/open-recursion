"""Count completions of each possible prefix without listing channels or orders."""
from itertools import product
from math import factorial


def signal(start, table, prefix):
    # Read the truth table as a set of input triples, rather than bit shifts.
    enabled = {key for key, digit in zip(product((0, 1), repeat=3),
                                          reversed(f"{table:08b}"), strict=True)
               if digit == "1"}
    m = start
    for j in range(1, len(prefix)):
        m = int((m, prefix[j-1], prefix[j]) in enabled)
    return m


def counts(start, table, depth):
    totals = [0, 0, 0]
    for prefix in product((0, 1), repeat=depth):
        extensions = 2**(4-depth) - int(len(set(prefix)) == 1)
        for locked in (0, 1):
            delta = signal(start, table, prefix) - signal(start, table, (locked,)*depth)
            totals[{1: 0, -1: 1, 0: 2}[delta]] += factorial(4)*extensions
    return totals
