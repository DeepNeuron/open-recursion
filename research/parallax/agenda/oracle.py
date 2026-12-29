"""Replay VI on visible submenus and search every pair of omission sets."""
from itertools import product, combinations, permutations
import json
import sys

if __package__:
    from ..evaluator_governance.oracle import judge
else:
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from research.parallax.evaluator_governance.oracle import judge

IDS = range(3)
SUB = range(8)
KINDS = ('world_only', 'rival_only', 'both')


def verdicts():
    # Code digit 0 blocks the action. The other four codes are ordinal pairs.
    for focal in IDS:
        other = [i for i in IDS if i != focal]
        rows = []
        for menu in product(range(5), repeat=3):
            local = []
            for mask in range(4):
                visible = {focal} | {a for i, a in enumerate(other) if mask >> i & 1}
                shown = [v if i in visible else 0 for i, v in enumerate(menu)]
                local.append(sum(1 << i for i, group in enumerate(judge(shown)) if focal in group))
            rows.append(local)
        for i, x in enumerate(rows):
            for j, y in enumerate(rows):
                # World masks 1, 2, 3. Each has rival masks 0, 1, 2, 3 in order.
                cells = x + y + [a & b for a, b in zip(x, y)]
                yield focal, i, j, *cells


def edges(g):
    return {(i, j) for i in IDS for j in IDS if g >> (3*i+j) & 1}


def removable(graph, r, c):
    return all((r >> i & 1) or (c >> j & 1) for i, j in graph)


def matching(graph):
    # Try all injections from chosen rows into distinct columns.
    for k in (3, 2, 1):
        if any(set(zip(rows, cols)) <= graph for rows in combinations(IDS, k)
               for cols in permutations(IDS, k)):
            return k
    return 0


def budgets():
    for g in range(512):
        graph = edges(g)
        covers = [(r.bit_count(), c.bit_count()) for r, c in product(SUB, repeat=2)
                  if removable(graph, r, c)]
        best = min(r+c for r, c in covers)
        disjoint = matching(graph)
        if best != disjoint:
            raise AssertionError(g)
        for p, q in product(range(4), repeat=2):
            can = any(r <= p and c <= q for r, c in covers)
            yield g, p, q, int(can), best, disjoint


def summary():
    false = {s: dict.fromkeys(KINDS, 0) for s in ('permitted', 'undominated', 'optimal')}
    misleading = 0
    for a, i, j, *cells in verdicts():
        for s, value in enumerate(cells):
            if value & cells[-1] != cells[-1]:
                raise AssertionError((a, i, j, s))
            if value == cells[-1]:
                continue
            misleading += 1
            kind = 'rival_only' if s >= 8 else 'world_only' if s % 4 == 3 else 'both'
            for b, table in enumerate(false.values()):
                table[kind] += (value ^ cells[-1]) >> b & 1
    feasible = mixed = 0
    graphs = set()
    grid = {(g, p, q): ok for g, p, q, ok, _, _ in budgets()}
    for (g, p, q), ok in grid.items():
        feasible += ok
        if ok and not grid[g, p, 0] and not grid[g, 0, q]:
            graphs.add(g)
            mixed += 1
    return dict(menu_displays=125**2*3*12, false_passes=false, changed_displays=misleading,
                budget_cases=len(grid), feasible=feasible, mixed_only_cases=mixed,
                mixed_only_graphs=len(graphs), matching_mismatches=0)


if __name__ == '__main__':
    if len(sys.argv) == 1:
        print(json.dumps(summary(), indent=2, sort_keys=True))
    else:
        for row in {'verdicts': verdicts, 'budgets': budgets}[sys.argv[1]]():
            print(*row)
