"""A second route via antichains, physical resource sets and feasibility at depth d."""
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, product
from pathlib import Path
import csv

ITEMS = (1, 2, 4)
SUBSETS = tuple(frozenset(c) for n in range(4) for c in combinations(ITEMS, n))
QUERIES = SUBSETS[1:-1]
# Minimal supports are exactly a nonempty antichain of nonempty subsets.
RULES = tuple(frozenset(c) for n in range(1, 8) for c in combinations(SUBSETS[1:], n)
              if all(not (a <= b or b <= a) for a, b in combinations(c, 2)))


def works(rule, resources):
    return any(r <= resources for r in rule)


def choices(rule):
    least = min(map(len, rule))
    return {s for s in rule if len(s) == least}


def check_panel(row):
    selected = set() if row["probes"] == "none" else set(map(int, row["probes"].split(".")))
    probes = [q for q in QUERIES if sum(q) in selected]
    # Group individual laws before taking the product. In unlocated
    # groups either component can be the target with its full multiplicity.
    groups = defaultdict(list)
    for r in RULES:
        groups[tuple(works(r, q) for q in probes)].append(r)
    count = world = exact = optimal = certain = 0
    for a, b in product(groups.values(), repeat=2):
        left = a*len(b)
        right = b*len(a)
        for candidates in ([left, right] if int(row["located"]) else [left+right]):
            count += 1
            world += 2-int(row["located"])
            exact += max(Counter(candidates).values())
            options = Counter(r for c in candidates for r in choices(c))
            best = max(options.values())
            optimal += best
            certain += best == len(candidates)
    for key, n in zip(("classes", "world", "self_map", "best_action", "common_cells"),
                      (count, world, exact, optimal, certain), strict=True):
        assert int(row[key]) == n, (row["mask"], row["located"], key, n)


@cache
def feasible(pool, depth, task):
    if task == "map":
        if len(pool) > 2**depth:
            return False
        if len(pool) == 1:
            return True
    elif any(all(q in choices(r) for r in pool) for q in SUBSETS):
        return True
    if depth == 0:
        return False
    for q in reversed(QUERIES):
        yes = frozenset(r for r in pool if works(r, q))
        no = pool-yes
        if yes and no and feasible(yes, depth-1, task) and feasible(no, depth-1, task):
            return True
    return False


def audit():
    with Path(__file__).with_name("panels.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert {(int(r["mask"]), int(r["located"])) for r in rows} == set(product(range(64), (0, 1)))
    assert len(rows) == 128
    for row in rows:
        assert row["probes"] == (".".join(str(i) for i in range(1, 7)
                                          if int(row["mask"]) & 2**(i-1)) or "none")
        check_panel(row)
    pool = frozenset(RULES)
    depths = {task: next(d for d in range(7) if feasible(pool, d, task))
              for task in ("act", "map")}
    excess, same_choice = Counter(), 0
    for a, b in product(RULES, repeat=2):
        safe = min(len(u | v) for u, v in product(a, b))
        same_choice += int(a != b and bool(choices(a) & choices(b)))
        for rule in (a, b):
            excess[safe-min(map(len, rule))] += 1

    # Compare with the first calculation only after solving independently.
    import world
    assert {sum(1 << sum(s) for s in SUBSETS if works(r, s)) for r in RULES} == set(world.LAWS)
    assert depths == {task: world.solve(world.LAWS, task)[0] for task in depths}
    assert same_choice == world.full_panel()["unequal_shared"]
    assert excess == world.full_panel()["extra_units"]
    print("Antichain check passed for", len(RULES), "laws and", len(rows), "panels")
    print("Depth feasibility", depths, "shared cheapest", same_choice, "extra cost", dict(excess))


if __name__ == "__main__":
    audit()
