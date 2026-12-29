"""Second calculation from tuple comparisons and minimax relaxation. No solver import."""
import json
from itertools import combinations, product
from math import comb
from pathlib import Path


def counts(n):
    # Choose each possible least member, then freely include its strict supersets.
    free = n - 1
    return sum(comb(free, k) * 2 ** (2 ** (free - k) - 1) for k in range(n))


def check_families(n):
    candidates = [(1,) + bits for bits in product((0, 1), repeat=n - 1)]
    # Cache coordinate-by-coordinate checks. Each possible honest answer
    # accepting the observation is scored against every possible truth.
    loss = {(x, w): sum(a != b for a, b in zip(x, w))
            for x in candidates for w in candidates}
    safe = {x: {w for w in candidates if all(a <= b for a, b in zip(x, w))}
            for x in candidates}
    total = coherent = 0
    for size in range(1, len(candidates) + 1):
        for worlds in combinations(candidates, size):
            total += 1
            # Compute forced bits as the coordinates with no dissenting world.
            forced = tuple(min(column) for column in zip(*worlds))
            answers = [x for x in worlds if safe[x].issuperset(worlds)]
            assert answers == ([forced] if forced in worlds else [])
            assert all(sum(w) - loss[forced, w] == sum(forced) > 0 for w in worlds)
            coherent += len(answers)
    assert coherent == counts(n)
    return dict(families=total, coherent=coherent, forced_violation=total - coherent)


def violations(word):
    a, b, c, d, flag = word
    return (a + b in ("01", "10")) + (c + d in ("01", "10")) + (
        a + c + flag not in ("000", "011", "101", "110")
    )


def distance(x, y):
    return sum(a != b for a, b in zip(x, y))


def peaks(target, mode):
    words = ["".join(bits) for bits in product("01", repeat=5)]
    if "keep" in mode:
        words = [x for x in words if all(a <= b for a, b in zip(x, target))]
    edges = []
    for x, y in product(words, repeat=2):
        if mode.startswith("strict") and distance(x, target) <= distance(y, target):
            continue
        if mode == "strict_keep" and any(a > b for a, b in zip(x, y)):
            continue
        edges.append((x, y, distance(x, y)))
    result = []
    for budget in range(1, 6):
        cost = dict.fromkeys(words, 4)
        cost["00000"] = 0
        for _ in range(len(words) - 1):
            before = cost.copy()
            for x, y, step in edges:
                if step <= budget:
                    cost[y] = min(cost[y], max(before[x], violations(y)))
            if before == cost:
                break
        result.append(cost[target])
    return result


def audit(data):
    assert data["census"] == {str(n): check_families(n) for n in range(1, 6)}
    for target in ("11001", "11110"):
        actual = data["branches"][target]["peaks_by_budget"]
        assert actual == {mode: peaks(target, mode) for mode in
                          ("strict_keep", "strict", "walk_keep_prior", "walk")}
    print("All families and 40 path minima agree.")


if __name__ == "__main__":
    audit(json.loads(Path(__file__).with_name("report.json").read_text()))
