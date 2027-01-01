"""Exact finite checks for PRE-9420. Run as a module, with no inputs."""
from collections import Counter, defaultdict
from itertools import combinations_with_replacement
import json


def width(capacity, budget, visible):
    """Shell numbers begin at one. The immediate next shell must be available."""
    used = sum(i * count for i, count in enumerate(visible, 1))
    seen = sum(visible)
    if any(x < 0 for x in visible) or seen > capacity or used > budget:
        raise ValueError("infeasible prefix")
    return min(capacity - seen, (budget - used) // (len(visible) + 1))


def worlds(capacity, budget):
    # Enumerate multisets of individual radii without consulting the bound.
    for n in range(capacity + 1):
        for radii in combinations_with_replacement(range(1, 6), n):
            if sum(radii) <= budget:
                yield tuple(radii.count(i) for i in range(1, 6))


def audit():
    counts = Counter()
    mismatches = []
    witnesses = {}
    for cap in range(1, 7):
        for budget in range(13):
            population = list(worlds(cap, budget))
            counts["worlds_across_models"] += len(population)
            last_failure = [-1] * 3
            for r in range(5):
                cells = defaultdict(set)
                for w in population:
                    cells[w[:r]].add(sum(w))
                for prefix, totals in cells.items():
                    counts["cells"] += 1
                    lo = sum(prefix)
                    hi = lo + width(cap, budget, prefix)
                    key = [cap, budget, prefix]
                    if totals != set(range(lo, hi + 1)):
                        mismatches.append(["range", key, sorted(totals), lo, hi])
                    for e in range(3):
                        estimates = [a for a in range(cap + 1)
                                     if all(abs(a - n) <= e for n in totals)]
                        if not estimates:
                            last_failure[e] = r
                        if bool(estimates) != (hi - lo <= 2 * e):
                            mismatches.append(["estimate", key, e, estimates])
                        for t in range(1, cap + 1):
                            labels = {n >= t for n in totals}
                            decide = len(labels) == 1
                            if decide != (hi < t or lo >= t):
                                mismatches.append(["threshold", key, t, sorted(labels)])
                            kind = { (True, True): "both", (False, False): "neither",
                                     (True, False): "estimate_only",
                                     (False, True): "decision_only" }[bool(estimates), decide]
                            counts[kind] += 1
                            if e == 1 and lo > 0 and hi > lo and kind not in witnesses:
                                witnesses[kind] = dict(capacity=cap, budget=budget,
                                                       visible=prefix, totals=sorted(totals),
                                                       error=e, threshold=t)
            for e, last in enumerate(last_failure):
                # Five shells truncate the observed worst radius at five.
                expected = 0 if cap <= 2 * e else min(5, budget // (2 * e + 1))
                counts["radius_checks"] += 1
                if last + 1 != expected:
                    mismatches.append(["radius", cap, budget, e, last + 1, expected])
    return dict(counts=counts, mismatches=mismatches, witnesses=witnesses)


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, indent=2))
