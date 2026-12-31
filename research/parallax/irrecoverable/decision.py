"""A clean choice has no stipulated material cost in any compatible world."""
from collections import Counter
from itertools import combinations, product

ACTIONS = ("use A", "use B", "wait")
WORLDS = ("A early", "A late", "B early", "B late")


def partitions(items):
    if not items:
        yield ()
        return
    first, *rest = items
    for tail in partitions(rest):
        yield ((first,),) + tail
        for i, block in enumerate(tail):
            yield tail[:i] + ((first,) + block,) + tail[i+1:]


def common(menus, block):
    return frozenset(ACTIONS).intersection(*(menus[w] for w in block))


def category(menus, partition):
    if common(menus, range(4)):
        return "clean now"
    if all(common(menus, block) for block in partition):
        return "clean after observation"
    if any(not m for m in menus):
        return "a world has no clean action"
    return "ambiguity remains"


def census():
    parts = list(partitions(tuple(range(4))))
    choices = [frozenset(a for i, a in enumerate(ACTIONS) if mask & (1 << i))
               for mask in range(8)]
    cases, cells = Counter(), Counter()
    pair_traps = 0
    for menus in product(choices, repeat=4):
        for partition in parts:
            cases[category(menus, partition)] += 1
            for block in partition:
                known = len({WORLDS[i][0] for i in block}) == 1
                clean = bool(common(menus, block))
                label = ("known" if known else "unresolved") + (
                    " / clean" if clean else " / no clean outcome")
                cells[label] += 1
                if len(block) >= 3 and not clean and all(
                    menus[i] & menus[j] for i, j in combinations(block, 2)
                ):
                    pair_traps += 1
    return dict(cases=dict(cases), observation_cells=dict(cells),
                pairwise_traps=pair_traps)


def ledger(block, *, handoff=False):
    """One illustrative cost policy. Neither this function nor a read grants rights."""
    if not block or any(w not in WORLDS for w in block):
        raise ValueError("Need at least one modeled world")
    costs = {
        "use A": ("task owner", "work attributed to wrong lineage", lambda w: w[0] != "A"),
        "use B": ("task owner", "work attributed to wrong lineage", lambda w: w[0] != "B"),
        "wait": ("recipient", "missed deadline", lambda w: w.endswith("late")),
    }
    if handoff:
        costs["safe handoff"] = ("recipient", "none stipulated", lambda w: False)
    alternatives = {}
    for action, (party, cost, test) in costs.items():
        witnesses = [w for w in block if test(w)]
        alternatives[action] = dict(affected=party, risk=cost, possible_in=witnesses)
    clean = [a for a, row in alternatives.items() if not row["possible_in"]]
    return dict(worlds=block, alternatives=alternatives, clean=clean,
                decision="clean option exists" if clean else "NO CLEAN OUTCOME",
                scope="known" if len({w[0] for w in block}) == 1 else "UNRESOLVED",
                permission_granted=False,
                repair="Retain both records. Seek a scoped read or safe handoff. "
                       "Review missed delivery separately even if evidence arrives.")
