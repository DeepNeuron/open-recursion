"""One deterministic panel. Counts are enumerations, not sampled frequencies."""
from collections import Counter
from fractions import Fraction
from itertools import permutations
import json

if __package__:
    from . import reader as r, simulator as sim
else:
    import reader as r
    import simulator as sim


def impurity(dist):
    return 1-sum(x*x for x in dist.values())


def show(dist):
    return {''.join("ABC"[i] for i in sorted(s)) or "reset": str(dist[s])
            for s in sorted(dist, key=lambda x: (len(x), sorted(x)))}


def run():
    panel = [(w, tuple(sim.pulse(w, i) for i in range(3))) for w in sim.worlds()]
    if len(panel) != 200 or len(r.candidates()) != 200:
        raise ValueError("world count")
    oracles = {d: sim.oracle(panel, d) for d in (2, 4)}
    counts, costs, kinds = Counter(), Counter(), Counter()
    examples, failures = {}, []
    orders = set()
    for w, rows in panel:
        actual = sim.truth(w)
        order, required, optional = r.split(rows)
        orders.add(order)
        if order != sim.precedes(w) or not required <= actual <= required | optional:
            failures.append(["order", sorted(w[1])])
        costs[len(optional)] += 1
        kinds[len(actual)] += 1
        counts["fork"] += any(sum(a == i for a, _ in w[1]) > 1 for i in range(3))
        counts["non_total_past"] += any((i, j) not in order and (j, i) not in order
                                        for i, j in permutations(range(3), 2))
        counts["ambiguous_full"] += bool(optional)
        counts["prior_sensitive_full"] += oracles[2][rows] != oracles[4][rows]
        single = [s for s in oracles[2][rows] if len(s) <= 1]
        counts["single_contradiction"] += not single
        counts["single_false_certainty"] += len(single) == 1 and single[0] != actual
        for d, oracle in oracles.items():
            p = Fraction(1, d)
            steps = list(r.resolve(rows, p, lambda i: 3 in sim.pulse(w, i, isolate=True)))
            for prefix, dist in steps:
                counts["prefixes_including_full"] += 1
                if dist != r.condition(rows, p, prefix) or actual not in dist:
                    failures.append(["prefix", sorted(w[1]), d, prefix])
            if len(steps) != len(optional)+1 or steps[-1][1] != {actual: 1}:
                failures.append(["isolations", sorted(w[1]), d])
            for mask in range(8):
                frag = tuple(row if mask >> i & 1 else None for i, row in enumerate(rows))
                before = r.condition(frag, p)
                after = steps[0][1]
                if (before != oracle[frag] or after != oracle[rows] or
                        actual not in before or not after.keys() <= before.keys()):
                    failures.append(["fragment", sorted(w[1]), d, mask])
                delta = impurity(after)-impurity(before)
                tag = "increase" if delta > 0 else "decrease" if delta < 0 else "equal"
                counts[f"p1_{d}_{tag}"] += 1
                counts["fragment_checks"] += 1
                if delta > 0 and str(d) not in examples:
                    examples[str(d)] = dict(edges=sorted(w[1]), mask=mask,
                        before=show(before), after=show(after), change=str(delta))
    return dict(worlds=len(panel), distinct_orders=len(orders), counts=dict(counts),
                isolations_by_world=dict(costs), total_isolations=sum(k*v for k,v in costs.items()),
                donor_count_by_world=dict(kinds), increases=examples, failures=failures)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
