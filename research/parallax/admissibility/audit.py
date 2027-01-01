"""Count finite counterexamples to proposed shortcuts. No sampling or live data."""
from collections import Counter
from itertools import product
import json

from .checker import assess


def audit():
    worlds = ["0", "1"]
    subsets = [[], ["0"], ["1"], worlds]
    relations = [[[x, ys] for x, ys in zip(worlds, adj)] for adj in product(subsets, repeat=2)]
    grades, shortcuts = Counter(), Counter()
    for first, second, q, e, p in product(relations, relations, subsets, subsets, subsets):
        report = assess(first=first, second=second, goal=q, evidence=e, premise=p, outcomes=worlds)
        grades[report["grade"]] += 1
        proved = bool(e) and set(e) <= set(p)
        safe = set(report["safe_sources"])
        flat = {x: {z for y in ys for z in dict(second)[y]} for x, ys in first}
        alternatives = {
            "reuse_full_record_as_summary": proved and report["direct"],
            "forget_intermediate_gaps": proved and all(flat[x] and flat[x] <= set(q) for x in p),
            "accept_vacuous_truth": proved and all(flat[x] <= set(q) for x in p),
            "one_success_per_source": proved and all(flat[x] & set(q) for x in p),
            "one_safe_source": proved and bool(set(p) & safe),
            "allow_empty_evidence": set(e) <= set(p) <= safe,
            "assume_premise": bool(e) and bool(p) and set(p) <= safe,
            "always_withhold": False,
        }
        for name, decision in alternatives.items():
            if decision != report["via_premise"]:
                shortcuts[name] += 1
    return {"models": sum(grades.values()), "grades": dict(grades), "disagreements": dict(shortcuts)}


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
