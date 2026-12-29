"""Post hoc checks on how much work the fixed symbolic decoder does."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json

from . import benchmark as b, lab, protocol as p


def coverage(rules):
    return sum(all(p.compile_rule(case, order, rules) is not None for order in lab.ORDERS)
               for case in lab.TRANSFER)


def random_library():
    # Count complete proposal histories by the set of accepted rules, not their multiplicity.
    states = {frozenset(): 1}
    for case in lab.ROUND1 | lab.ROUND2:
        additions = Counter()
        for expr in lab.designs(case):
            rule = lab.abstract(case, "native", expr)
            additions[frozenset([rule]) if lab.invariant(rule) else frozenset()] += 1
        for _ in p.SEATS:
            nxt = Counter()
            for rules, paths in states.items():
                for new, count in additions.items():
                    nxt[rules | new] += paths * count
            states = nxt
    masses = Counter()
    for rules, paths in states.items():
        masses[coverage(sorted(rules))] += paths
    return {k: Fraction(v, sum(masses.values())) for k, v in masses.items()}


def analyze(history):
    rules = list(p.archive(history, None, "shared"))
    minimum = next((size for size in range(len(rules)+1)
                    if any(coverage(s) == len(lab.TRANSFER) for s in combinations(rules, size))), None)
    without = {s: coverage(p.archive([r for r in history if r[0] != s], None, "shared"))
               for s in p.SEATS}
    masses = random_library()
    return dict(minimum_rules=minimum, leave_one_out=without,
                random_full=float(masses.get(len(lab.TRANSFER), 0)),
                random_mean=float(sum(k*v for k, v in masses.items())))


if __name__ == "__main__":
    print(json.dumps(analyze(b.score()["calibration"]), indent=2))
