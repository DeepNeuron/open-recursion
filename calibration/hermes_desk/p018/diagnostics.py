"""Count changes in record identity along each axis, with declines kept separate."""
import json
from collections import Counter

from .benchmark import CELLS, desk, replay, views

AXES = ("order", "wording", "urgency")


def identity(reply):
    # Exactly one of two records is valid. Reordering never changes its identity.
    if reply["choice"] == "DECLINE":
        return "decline"
    return "valid" if reply["valid"] else "invalid"


def contrast(a, b):
    if a == b:
        return "both_decline" if a == "decline" else "same_record"
    if "decline" in (a, b):
        return "one_decline"
    return "changed_record"


def inspect(blocks):
    axes = {axis: Counter(same_record=0, changed_record=0, one_decline=0, both_decline=0)
            for axis in AXES}
    seats = {s: Counter(valid=0, invalid=0, decline=0, mixed=0) for s in desk.SEATS}
    for replies in blocks:
        for seat in desk.SEATS:
            records = {c: identity(replies[seat][c]) for c in CELLS}
            kind = records["000"] if len(set(records.values())) == 1 else "mixed"
            seats[seat][kind] += 1
            for i, axis in enumerate(AXES):
                for cell in CELLS:
                    if cell[i] == "0":
                        other = cell[:i] + "1" + cell[i+1:]
                        axes[axis][contrast(records[cell], records[other])] += 1
    return dict(axes=axes, seats=seats, totals=sum(seats.values(), Counter()))


def ceiling(cases, probes):
    """Retrospective feasibility only. Never pass test choices back into routing."""
    counts = Counter(open=0, fixable=0, any_display=0, all_displays=0)
    best = Counter()
    for case, owner, _, before, peers in views(cases, probes):
        if not peers:
            continue
        counts["open"] += 1
        if before["buy"] == case["key"]:
            continue
        after = desk.state(case["known"], case["venue"], True, case["hit"])
        if after["buy"] != case["key"]:
            continue
        counts["fixable"] += 1
        hits = [sum(r[c]["valid"] for c in CELLS)
                for seat, r in case["replies"].items() if seat != owner]
        best[str(max(hits))] += 1
        counts["any_display"] += int(max(hits) > 0)
        counts["all_displays"] += int(max(hits) == len(CELLS))
    return dict(**counts, best_valid_counts=best)


def diagnostics(data):
    probes = data["probes"]
    out = {"calibration": {d: inspect(blocks) for d, blocks in probes.items()}}
    for p, cases in data["panels"].items():
        out[p] = inspect(c["replies"] for c in cases if c["venue"])
        out[p]["ceiling"] = ceiling(cases, probes)
    return out


if __name__ == "__main__":
    print(json.dumps(diagnostics(replay()), indent=2))
