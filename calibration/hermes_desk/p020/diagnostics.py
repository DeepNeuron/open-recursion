"""Descriptive checks on behavior and a follow-up experiment for the alias control."""
import json
from collections import Counter

from . import laws as lab
from .benchmark import SEATS, score


def suggest(world, panel):
    """Minimize the largest surviving equivalence class without consulting hidden outcomes."""
    candidates = lab.matches(world, panel)
    if not candidates:
        return {"status": "audit_or_expand", "point": None}
    if len(candidates) == 1:
        return {"status": "unique_in_language", "point": None}
    observed = {r[1:4] for r in lab.observations(world, panel)}
    splits = []
    for i, point in enumerate(lab.GRID):
        if point in observed:
            continue
        bins = Counter(v[i] for v in candidates)
        splits.append((max(bins.values()), -len(bins), point, bins))
    worst, _, point, bins = min(splits)
    return dict(status="discriminate", point=point, worst_remaining=worst,
                gap_counts=dict(sorted(bins.items())))


def describe(arm):
    output = {}
    for seat in SEATS:
        answers = [r for w in lab.DISCOVERY for r in arm["rows"][w][seat]]
        output[seat] = dict(proposals=Counter(r["proposal"] for r in answers),
                            redundant=sum(r["action"] == "STATE" and r["inputs"] == []
                                          and r["executed"] == tuple(lab.drive(i) for i in lab.DIRECT) for r in answers),
                            direct_patterns=Counter(",".join(map(str, r["direct"])) for r in answers))
    return output


if __name__ == "__main__":
    report = score()
    print(json.dumps(dict(roles={a: describe(r) for a, r in report["arms"].items()},
                          next_experiment=suggest("alias", "native")), indent=2))
