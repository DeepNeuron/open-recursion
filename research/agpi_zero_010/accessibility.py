"""Exploratory controls after seeing the primary/reversed asymmetry."""
import json
if __package__:
    from .capacity import RULES, run, scores
else:
    from capacity import RULES, run, scores


def neighbors(g):
    for other in RULES:
        if sum(abs(x-y) for x, y in zip(g, other)) == 1:
            yield other


def barrier(cost):
    # Minimum possible peak excess above the fixed-four plateau over
    # all unit mutation paths to an optimum. Flood increasing sublevels.
    start = (0, 4, 1)
    for ceiling in sorted(set(cost.values())):
        if ceiling < cost[start]:
            continue
        reached = {start}
        stack = [start]
        while stack:
            for n in neighbors(stack.pop()):
                if n not in reached and cost[n] <= ceiling:
                    reached.add(n)
                    stack.append(n)
        if min(map(cost.get, reached)) == min(cost.values()):
            return ceiling - cost[start]
    raise AssertionError("Disconnected graph")


def mirrored(curves, q):
    # Keep the original default size locus but let it serve the late
    # instead of the early prediction. The same physical mutation is used.
    original = scores(curves, q)
    return {(buy, a, b): original[buy, b, a] if buy else original[buy, a, b]
            for buy, a, b in RULES}


def control(data):
    curves = data["early_late"]
    result = {}
    for q, opposite in ((9, "reversed"), (1, "primary")):
        alternate = mirrored(curves, q)
        assert alternate == scores(curves, 10-q)
        # Thus every seeded trajectory is coupled, not fresh evidence.
        rows = [run(seed, alternate) for seed in range(32)]
        assert rows == data["arms"][opposite]["by_seed"]
        result[q] = {"barrier_x20": barrier(scores(curves, q)),
                     "mirrored_barrier_x20": barrier(alternate),
                     "mirrored_hits": sum(r[3] == min(alternate.values()) for r in rows)}
    return result


if __name__ == "__main__":
    from pathlib import Path
    print(json.dumps(control(json.loads(Path(__file__).with_name("report.json").read_text())),
                     sort_keys=True))
