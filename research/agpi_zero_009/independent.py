"""Reverse search over final partitions. No imports from the forward solver."""
import json
from collections import Counter
from itertools import permutations, product
from pathlib import Path


def reverse(k):
    # Minimize over all final label pairs. Histories must be separated early
    # exactly where their required final labels differ. The largest early
    # block can be assigned zero. Each output bit gets a weighted majority.
    best = dict.fromkeys(("primary", "advance", "blind", "noise", "free",
                          "severe", "expensive"), 10**6)
    worlds = {"primary": (1, 4, 39, 2), "severe": (1, 4, 39, 8),
              "free": (0, 0, 39, 2), "noise": (1, 4, 20, 20),
              "expensive": (1, 50, 39, 2)}
    for a, b in product(product(range(k), repeat=4), repeat=2):
        pairs = Counter(zip(a, b))
        advance = 8 - max(Counter(a).values()) - max(Counter(b).values())
        before = 8 - 2 * max(pairs.values())
        after = 8 - a.count(0) - b.count(0)
        votes = []
        for state in set(a + b):
            for j, (main, other) in enumerate(((a, b), (b, a))):
                votes.append((sum(main[h] == state and (h >> j) % 2 == 1 for h in range(4)),
                              main.count(state),
                              sum(other[h] == state and (h >> j) % 2 == 1 for h in range(4)),
                              other.count(state)))
        for name, (s, t, p, q) in worlds.items():
            if len(pairs) > k and name != "primary":
                continue
            damage = sum(min(x*p + y*q, (n-x)*p + (m-y)*q) for x, n, y, m in votes)
            tail = t * after + damage
            if name == "primary":
                best["advance"] = min(best["advance"], advance + tail)
                if a == b:
                    best["blind"] = min(best["blind"], before + tail)
            if len(pairs) <= k:
                best[name] = min(best[name], s * before + tail)
    return best


def audit(data):
    for k in range(1, 5):
        check = reverse(k)
        assert check["primary"] == data["late"][k-1]
        assert check["advance"] == data["advance"][k-1]
        if k == 4:
            for name, row in data["worlds"].items():
                assert check[name] == row["loss"], name
    # Directly count 40 outcomes per row, including the doubled last penalty.
    for arm in data["populations"].values():
        for row in arm["by_seed"]:
            g = list(map(int, row["table"]))
            loss = 0
            for h, j in product(range(4), range(2)):
                first = g[h]
                last = g[4 + j*4 + first]
                loss += int(first > 0) + 4*int(last > 0)
                for event in range(40):
                    bit = j if event < 39 else 1-j
                    if (g[12 + last] >> bit) % 2 != (h >> bit) % 2:
                        loss += 1 if event < 39 else 2
            assert loss == row["loss"]


def equality_cases(data):
    # Equality in Lean forces a bijective early code. The two active
    # cases in each branch together require all three nondefault words.
    # Thus the decoder is bijective too. Each pair of permutations fixes
    # every map entry, since every early label occurs.
    optima = set()
    for code, read in product(permutations(range(4)), repeat=2):
        table = list(code) + [0]*8 + list(read)
        for bit, h in product(range(2), range(4)):
            if (h >> bit) % 2 != (read[0] >> bit) % 2:
                table[4 + 4*bit + code[h]] = read.index(h)
        optima.add("".join(map(str, table)))
    assert len(optima) == data["worlds"]["primary"]["tables"] == 576
    for arm in data["populations"].values():
        for r in arm["by_seed"]:
            assert (r["table"] in optima) == (r["loss"] == 26)


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("report.json").read_text())
    audit(data)
    equality_cases(data)
    print("Reverse minima and all 64 champion scores agree.")
