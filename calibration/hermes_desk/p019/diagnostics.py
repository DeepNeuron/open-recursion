"""Descriptive matched checks for the effect of updating routes after a failure."""
import json
from collections import Counter

from .benchmark import CELLS, SHARED, desk, outcome, replay, scene, trial


def compare(cases, probes):
    counts = Counter(requests=0, schedules=0, changed_paths=0, changed_views=0,
                     adaptive_only=0, fixed_only=0, robust_wins=0, robust_losses=0)
    for router, case, owner, flip, before, archive in scene(cases, probes):
        if router is None:
            continue
        counts["requests"] += 1
        changed, fixed, adaptive = False, [], []
        for s in SHARED:
            a, b = [trial(router, case, owner, flip, before, policy, s, archive)
                    for policy in ("adaptive", "fixed")]
            assert a["events"][0] == b["events"][0]
            counts["schedules"] += 1
            if a["events"] != b["events"]:
                counts["changed_paths"] += 1
                changed = True
            adaptive.append(a["gain"])
            fixed.append(b["gain"])
            counts["adaptive_only"] += int(a["gain"] > b["gain"])
            counts["fixed_only"] += int(a["gain"] < b["gain"])
        counts["changed_views"] += int(changed)
        counts["robust_wins"] += int(min(adaptive) > min(fixed))
        counts["robust_losses"] += int(min(fixed) > min(adaptive))
    return counts


def coverage(cases, probes):
    """Can even a retrospective choice from every other seat supply a valid answer?"""
    counts = Counter(fixable=0, covered_all=0, unanimous_wrong=0, no_valid=0, silent=0)
    for router, case, owner, _, before, _ in scene(cases, probes):
        if router is None or before["buy"] == case["key"]:
            continue
        after = desk.state(case["known"], case["venue"], True, case["hit"])
        if after["buy"] != case["key"]:
            continue
        counts["fixable"] += 1
        missing = 0
        for c in CELLS:
            kinds = {outcome(r[c]) for s, r in case["replies"].items() if s != owner}
            if "verified" not in kinds:
                missing += 1
                counts["no_valid"] += 1
                counts["unanimous_wrong"] += int(kinds == {"rejected"})
                counts["silent"] += int(kinds == {"declined"})
        counts["covered_all"] += int(missing == 0)
    return counts


if __name__ == "__main__":
    data = replay()
    print(json.dumps({p: dict(routes=compare(rows, data["probes"]),
                              ceiling=coverage(rows, data["probes"]))
                      for p, rows in data["panels"].items()}, indent=2))
