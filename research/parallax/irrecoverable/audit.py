"""Cross-check the fork matcher and the decision census with separate oracles."""
from collections import Counter
from itertools import product
import json

from . import decision as d
from . import fork as f


def selection_grid():
    tally = Counter()
    for a, b in [(3, 8), (8, 3), (5, 5)]:
        sides = f.fork(a, b)
        heads = (sides[0].head, f.Head.commit(f.TASK, 7, f.Checkpoint(f.FAILED, f.FAILED)))
        for task, source, read, name, epoch, content in product(
                (f.TASK, "another"), (f.SOURCE, "local"), ("r1", "r0", ""),
                ("A", "B", "C"), sorted({a, b, 9}), (0, 1)):
            obs = f.Read(task, source, read, name, epoch, heads[content])
            receipt = f.assess(sides, "r1", [obs])
            winners = [r.lineage for r in receipt.findings if r.scope != "unknown"]
            expected = []
            if (task, source, read, content) == (f.TASK, f.SOURCE, "r1", 0):
                if (name, epoch) in (("A", a), ("B", b)):
                    expected = [name]
            if winners != expected:
                raise AssertionError((obs, winners, expected))
            tally["selected" if expected else "rejected"] += 1
    return dict(tally)


def policy_audit():
    # Generate partitions as restricted growth strings. A two-bit field per
    # world would waste a code, so use a 12-bit mask of world/action pairs.
    counts, cells = Counter(), Counter()
    traps = 0
    for labels in product(range(4), repeat=4):
        if any(x > 1 + max(labels[:i], default=-1) for i, x in enumerate(labels)):
            continue
        blocks = [tuple(w for w in range(4) if labels[w] == k)
                  for k in range(max(labels) + 1)]
        policies = [sum(1 << (3*w + moves[labels[w]]) for w in range(4))
                    for moves in product(range(3), repeat=len(blocks))]
        constant = [sum(1 << (3*w + a) for w in range(4)) for a in range(3)]
        for allowed in range(4096):
            menus = tuple(frozenset(d.ACTIONS[a] for a in range(3)
                                    if allowed & (1 << (3*w + a))) for w in range(4))
            if any(allowed & p == p for p in constant):
                label = "clean now"
            elif any(allowed & p == p for p in policies):
                label = "clean after observation"
            elif any(allowed & (7 << (3*w)) == 0 for w in range(4)):
                label = "a world has no clean action"
            else:
                label = "ambiguity remains"
            if d.category(menus, blocks) != label:
                raise AssertionError((labels, allowed))
            counts[label] += 1
            for block in blocks:
                rejected = [{a for a in range(3) if not allowed & (1 << (3*w+a))}
                            for w in block]
                no_clean = len(set.union(*rejected)) == 3
                known = max(block) < 2 or min(block) >= 2
                cells[("known" if known else "unresolved") +
                      (" / no clean outcome" if no_clean else " / clean")] += 1
                if no_clean and len(block) >= 3 and all(
                        len(x | y) < 3 for x in rejected for y in rejected):
                    traps += 1
    return dict(cases=dict(counts), observation_cells=dict(cells), pairwise_traps=traps)


def report():
    table = d.census()
    if table != policy_audit():
        raise AssertionError("Decision oracle disagrees")
    return dict(grid=selection_grid(), fork=f.replay(), census=table, ledgers=[
        d.ledger(("A early", "B early")),
        d.ledger(("A late", "B late")),
        d.ledger(("A late", "B late"), handoff=True),
        d.ledger(("A late",)),
    ])


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
