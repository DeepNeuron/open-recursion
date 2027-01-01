"""Forward replay. Every path consumes a new lane, so used masks grow strictly."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from .reader import EDGES, read

FROZEN = "644c69021018ef19fc9455b82847318bed1d2c2e1fdc45001cbbbbb8d0c01904"
STATES = tuple(x for x in product(range(9), repeat=4) if sum(x) == 8)
ALL = (1 << len(EDGES)) - 1
INDEX = {x: i for i, x in enumerate(STATES)}


def move(stock, u, v):
    if not stock[u]:
        return None
    result = list(stock)
    result[u] -= 1
    result[v] += 1
    return INDEX[tuple(result)]


NEXT = [[move(x, u, v) for x in STATES] for u, v in EDGES]


def histories(cap):
    """Return one row per allowed graph, keyed by terminal state index."""
    rows = [{} for _ in range(ALL + 1)]
    for i, x in enumerate(STATES):
        if max(x) <= cap:
            rows[0][i] = (1 << i, 1)
    for used, row in enumerate(rows):
        for k, table in enumerate(NEXT):
            bit = 1 << k
            if used & bit:
                continue
            target = rows[used | bit]
            for i, (starts, count) in row.items():
                j = table[i]
                if j is not None:
                    old, n = target.get(j, (0, 0))
                    target[j] = (starts | old, min(2, n + count))
        # This exact used set is complete. Keep all starts, multiplicity
        # saturated at two, intersection of used lanes and any movement.
        for i, (starts, count) in row.items():
            row[i] = starts, count, used, bool(used)

    # Subset transform. At each bit the two families are disjoint, so
    # counting a sequence never depends on how many graphs contain it.
    for k in range(len(EDGES)):
        bit = 1 << k
        for graph, row in enumerate(rows):
            if graph & bit:
                for i, (starts, count, must, moved) in rows[graph ^ bit].items():
                    old, n, common, active = row.get(i, (0, 0, ALL, False))
                    row[i] = (starts | old, min(2, n + count), must & common,
                              moved or active)
    return rows


def score(cap):
    rows = histories(cap)
    totals = Counter(rejected=0)
    for graph, row in enumerate(rows):
        indegree = [0] * 4
        for k, (_, v) in enumerate(EDGES):
            indegree[v] += (graph >> k) & 1
        for i, x in enumerate(STATES):
            answer = read(graph, x, cap)
            if i not in row:
                if answer is not None:
                    raise AssertionError((cap, graph, x, answer, "unreachable"))
                totals["rejected"] += 1
                continue
            starts, count, must, moved = row[i]
            static = i in rows[0]
            # A singleton can certify an arrival only if its destination
            # ends at the initial ceiling plus every available arrival.
            group = sum(1 << k for k, (_, v) in enumerate(EDGES)
                        if must >> k & 1 and x[v] < cap + indegree[v])
            expected = not static, must, group
            if answer != expected:
                raise AssertionError((cap, graph, x, answer, expected))
            totals["feasible"] += 1
            totals["movement_required"] += not static
            totals["movement_without_common_lane"] += not static and not must
            totals["forced_cells"] += bool(must)
            totals["forced_instances"] += must.bit_count()
            totals["group_only_instances"] += group.bit_count()
            totals["forced_multiple_starts_multiple_orders"] += bool(
                must and starts.bit_count() > 1 and count == 2)
            totals["forced_one_start_multiple_orders"] += bool(
                must and starts.bit_count() == 1 and count == 2)
            totals["static_and_moving"] += static and moved
    return dict(totals)


def report():
    if sha256(Path(__file__).with_name("reader.py").read_bytes()).hexdigest() != FROZEN:
        raise ValueError("reader differs from freeze")
    return {"reader_sha256": FROZEN, "graphs": ALL + 1, "inventories": len(STATES),
            "by_cap": {str(c): score(c) for c in (2, 3, 8)}}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
