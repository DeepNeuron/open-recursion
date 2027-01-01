"""Compare the frozen reader with every legal ordered trace and explicit deletions."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, combinations_with_replacement
import json
from pathlib import Path

from . import reader as rd

FROZEN = "60ffa9ffb75d475f5bb94e70908c5e3bdafb9bfd8ac4dee3bc4d39f92deb12db"
STATES = rd.STATES


def paths():
    """Record which laws can finish at each endpoint without each event."""
    reach = dict.fromkeys(STATES, 0)
    still = dict.fromkeys(STATES, 0)
    avoid = {x: [0] * 6 for x in STATES}
    budgets = [0] * 7
    for i, (start, graph) in enumerate(rd.LAWS):
        bit = 1 << i
        for k in range(graph.bit_count(), 7):
            budgets[k] |= bit
        stack = [(start, 0)]
        while stack:
            x, used = stack.pop()
            reach[x] |= bit
            if not used:
                still[x] |= bit
            for k, (u, v) in enumerate(rd.EDGES):
                if used >> k & 1:
                    continue
                avoid[x][k] |= bit
                if graph >> k & 1 and x[u]:
                    y = list(x)
                    y[u] -= 1
                    y[v] += 1
                    stack.append((tuple(y), used | (1 << k)))
    return reach, still, avoid, budgets


def erase(rows, reach, universe):
    for r in range(4):
        laws = 0
        for retained in combinations(rows, 3 - r):
            mask = universe
            for x in retained:
                mask &= reach[x]
            laws |= mask
        yield laws


def members(laws):
    while laws:
        bit = laws & -laws
        yield rd.LAWS[bit.bit_length() - 1]
        laws ^= bit


def multiple(laws):
    x, g = rd.LAWS[(laws & -laws).bit_length() - 1]
    # One contiguous block per start, same graph at offsets of 64.
    same_graph = (rd.ALL // ((1 << 64) - 1)) << g
    return bool(laws & ~rd.STARTS[x]) and bool(laws & ~same_graph)


def report():
    if sha256(Path(rd.__file__).read_bytes()).hexdigest() != FROZEN:
        raise ValueError("reader differs from freeze")
    reach, still, avoid, budgets = paths()
    for x in STATES:
        if (rd.support(x), rd.STARTS[x], rd.avoiding(x)) != (
                reach[x], still[x], tuple(avoid[x])):
            raise AssertionError(("trace disagreement", x))

    @lru_cache(None)
    def census(laws):
        """Compute each distinct archive law set once. Keep every multiplicity."""
        c = Counter()
        c["archives"] = 1
        c["feasible_archives"] = int(bool(laws))
        c["bounded_start"] = int(bool(laws) and any(
            not laws & rd.STARTS[x] for x in STATES if max(x) == 6))
        c["excluded_lane"] = int(bool(laws) and any(not laws & b for b in rd.LANES))
        c["unique_law"] = int(laws.bit_count() == 1)
        signature = 0
        for i, x in enumerate(STATES):
            compatible = laws & reach[x]
            answer = rd.decide(laws, x)
            if not compatible:
                if answer is not None:
                    raise AssertionError(("infeasible", laws, x))
                c["rejected"] += 1
                continue
            common = 63
            for k, allowed in enumerate(avoid[x]):
                if laws & allowed:
                    common ^= 1 << k
            movement = (laws & still[x]) == 0
            if answer != (compatible, movement, common):
                raise AssertionError(("attribution", laws, x, answer))
            signature |= common << (6 * i)
            c["feasible"] += 1
            c["movement"] += movement
            c["movement_only"] += movement and common == 0
            c["forced"] += bool(common)
            c["instances"] += common.bit_count()
            c["multiple_starts_and_graphs"] += bool(common and multiple(compatible))
        return c, signature

    totals = {(k, r): Counter() for k in range(7) for r in range(4)}
    for rows in combinations_with_replacement(STATES, 3):
        oracle = list(erase(rows, reach, budgets[6]))
        previous = 0
        for k in range(7):
            layers = rd.archive(enumerate(rows), k)
            if layers != tuple(s & budgets[k] for s in oracle):
                raise AssertionError(("archive disagreement", rows, k))
            if k == 6 and layers[0] and census(layers[0])[0]["excluded_lane"]:
                raise AssertionError("unbudgeted exclusion")
            for r, laws in enumerate(layers):
                counts, _ = census(laws)
                totals[k, r].update(counts)
            current = census(layers[0])[1]
            relaxed = census(layers[1])[1]
            totals[k, 0]["lost_at_one_error"] += (current & ~relaxed).bit_count()
            if k:
                totals[k - 1, 0]["lost_at_extra_lane"] += (previous & ~current).bit_count()
            previous = current

    # For every graph and target a reset directly to that target has an empty path.
    for i, (x, _) in enumerate(rd.LAWS):
        if not still[x] >> i & 1:
            raise AssertionError(("reset", i))
    columns = sorted(set().union(*(c.keys() for c in totals.values())) -
                     {"lost_at_one_error", "lost_at_extra_lane"})
    table = []
    for (k, r), c in totals.items():
        if k == 6 and c["excluded_lane"]:
            raise AssertionError("unbudgeted exclusion")
        row = dict(lanes=k, errors=r, **{name: c[name] for name in columns})
        if r == 0:
            row["lost_at_one_error"] = c["lost_at_one_error"]
            if k < 6:
                row["lost_at_extra_lane"] = c["lost_at_extra_lane"]
        table.append(row)
    return {"reader_sha256": FROZEN, "laws": len(rd.LAWS), "by_budget": table}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
