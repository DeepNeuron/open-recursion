"""Second calculation with explicit truth rows, indifference prices and bit masks."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path


def evaluate(tables):
    # A table is new if toggling either input can matter on some row.
    rows = []
    for i, plan in enumerate(tables):
        options = {tuple((t >> k) & 1 for k in range(4)) for t in plan}
        def joint(a, b, c, d):
            return (a != b or c != d) and (a != c or b != d)
        default = [(plan[0] >> k) % 2 for k in range(4)]
        matches = sum(x == y for x, y in zip(default, (0, 0, 1, 1), strict=True))
        rows.append([4 if i == 0 else 0, matches, len(options),
                     sum(joint(*x) for x in options)])
    return rows


def audit():
    import panel
    record = json.loads(Path(__file__).with_name("panel.json").read_text())
    rows = evaluate(panel.TABLES)
    assert rows == record["features"]
    gaps, free = [], Counter()
    pairs = list(combinations(range(4), 2))
    # Enumerate by separators. Infer net prices directly from feature differences.
    for x, y, z in combinations(range(9), 3):
        weights = (x, y-x-1, z-y-1, 8-z)
        def gap(i, j):
            return sum(weights[k]*(rows[i][k]-rows[j][k]) for k in range(4))
        free["".join("ABCD"[i] for i in range(4)
                     if all(gap(i, j) >= 0 for j in range(4)))] += 1
        gaps.append([gap(i, j) for i, j in pairs])
        direct = panel.scores(weights)
        for (i, j), price in zip(pairs, gaps[-1], strict=True):
            assert panel.sweep(direct[i], direct[j]) == "L"*(24+price)+"="+"R"*(24-price)
    assert record["prices"]["free"] == free
    for k in range(64):
        ids = [i for i in range(6) if k & (1 << i)]
        key = " ".join("ABCD"[pairs[i][0]]+"ABCD"[pairs[i][1]] for i in ids)
        assert record["prices"]["subset_classes"][key or "none"] == len({
            tuple(g[i] for i in ids) for g in gaps})
    checked = 0
    for mask in range(16):
        key = "".join("pblr"[i] for i in range(4) if mask >> i & 1) or "none"
        for name, useful in (("P", {7, 15}), ("C", {7})):
            buys = set()
            for v in {w & mask for w in range(16)}:
                cell = {w for w in range(16) if w & mask == v}
                # Buying costs one in false positives. Abstaining costs
                # three in missed positives. Equality goes to abstention.
                if len(cell-useful) < 3*len(cell & useful):
                    buys |= cell
            loss = len(buys-useful)+3*len(useful-buys)
            assert record["continuity"][key][name] == dict(
                buys=len(buys), missed=len(useful-buys), errors=len(buys ^ useful),
                regret=str(Fraction(loss, 16)))
            for w in range(16):
                world = tuple((w >> i) & 1 for i in range(4))
                obs = [i for i, label in enumerate("pblr") if label in key]
                assert panel.decision(world, obs, name) == (w in buys)
                checked += 1
    print("Cross-check passed for 84 mixtures, 64 subsets and", checked, "world decisions")


if __name__ == "__main__":
    audit()
