"""Descriptive checks on the recorded matrix. Does not change the registered estimands."""
import json
from collections import Counter

from .benchmark import OFFERS, ORDERS, SEATS, outcome, replay


def inspect(cases):
    positions = {s: Counter(both_delivered=0, same_record=0, same_position=0) for s in SEATS}
    routes = {order: Counter() for order in ORDERS}
    for case in cases:
        if case["venue"] is None:
            continue
        for seat in SEATS:
            a, b = [r[seat]["choice"] for r in case["replies"]]
            positions[seat].update((a, b))
            if "DECLINE" not in (a, b):
                positions[seat]["both_delivered"] += 1
                positions[seat]["same_record" if a != b else "same_position"] += 1
        for world in case["worlds"]:
            if not world["peers"]:
                continue
            for order in ORDERS:
                skill = outcome(world, "skill", order)
                complement = outcome(world, "complement", order)
                # Post hoc sensitivity only. Registered fees remain unchanged.
                for name, result in (("skill", skill), ("complement", complement)):
                    routes[order][name+"_quoted_cents"] += OFFERS[result["peer"]][0]
                if skill["peer"] == complement["peer"]:
                    routes[order]["unchanged"] += 1
                    continue
                counts = routes[order]
                counts["rerouted"] += 1
                for name, result in (("skill", skill), ("complement", complement)):
                    counts[name+"_"+result["outcome"]] += 1
                counts["same_action" if skill["buy"] == complement["buy"] else
                       "win" if complement["buy"] == case["key"] else "loss"] += 1
    return dict(positions=positions, routes=routes)


if __name__ == "__main__":
    result = replay()
    print(json.dumps({k: inspect(result[k]["cases"]) for k in ("faults", "original")}, indent=2))
