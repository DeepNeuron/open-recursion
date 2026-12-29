"""Post hoc label sensitivity of rule 03 on the market replay under tariff B."""
from collections import Counter
from itertools import permutations

from . import lab


def distribution():
    original = lab.menu("replay", "b", "plain")
    counts = Counter()
    for order in permutations(original.values()):
        # Hold station columns, routes and prices fixed. Only tie priority varies.
        menu = dict(zip(lab.LETTERS, order, strict=True))
        policy = lab.policy(menu, "03")
        counts[max(lab.costs(menu, policy))] += 1
    return dict(sorted(counts.items()))


if __name__ == "__main__":
    print(distribution())
