"""Exploratory sweep over labeled undirected simple graphs without isolates."""
from fractions import Fraction
from itertools import combinations
from math import lcm
import json


def sweep():
    pairs = list(combinations(range(6), 2))
    unit = lcm(1, 2, 3, 4, 5)
    # t3 uses 6 possible readers and 3! orders, t4 uses 6 and 4!.
    denom = 20*6*24*unit**3
    report = {"all": {}, "connected": {}}
    for mask in range(1 << len(pairs)):
        g = [[] for _ in range(6)]
        for k, (i, j) in enumerate(pairs):
            if (mask >> k) & 1:
                g[i].append(j)
                g[j].append(i)
        if not all(g):
            continue
        seen = {0}
        for _ in range(5):
            seen |= {v for u in seen for v in g[u]}
        w = [unit//len(peers) for peers in g]
        numerator = 13*(denom//20)
        for i, adj in enumerate(g):
            for j in adj:
                for k in g[j]:
                    if k == i:
                        continue
                    # Distinct fourth vertices exclude the predecessor
                    # and the reader in case they are adjacent to k.
                    exits = len(g[k])-1-int(i in g[k])
                    numerator += w[i]*w[j]*(12*unit + exits*w[k])
        for label, row in report.items():
            if label == "connected" and len(seen) < 6:
                continue
            row["graphs"] = row.get("graphs", 0)+1
            for key, sign in (("min", -1), ("max", 1)):
                if key not in row or sign*(numerator-row[key]["value"]) > 0:
                    row[key] = dict(value=numerator, witnesses=0, example=g)
                if numerator == row[key]["value"]:
                    row[key]["witnesses"] += 1
    for row in report.values():
        for key in ("min", "max"):
            edge = row[key]
            edge["share"] = str(Fraction(edge.pop("value"), denom))
    return report


if __name__ == "__main__":
    print(json.dumps(sweep(), indent=2))
