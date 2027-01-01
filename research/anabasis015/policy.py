"""Compile archive-specific yes/no trees. Inputs are evidence, never a true world."""
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).parent
ALL = (1 << 64) - 1
# Query 0,1,2 read the first table at 01,10,11. Queries 3,4,5 read the second.
YES = tuple(sum(1 << w for w in range(64) if w >> q & 1) for q in range(6))


def proposals():
    data = (HERE / "proposals.txt").read_bytes()
    if sha256(data).hexdigest() != "26a25a033a266b7a54c39d56b82dcee68f9cdf5db2e1fab13a52d8ff9127f59a":
        raise ValueError("proposal panel changed")
    return [tuple(int(v, 16) for v in line.split()) for line in data.splitlines()]


def combine(t, a, b):
    # Bit x of a word is its output for the active input mask x.
    return ((b & ~a if t & 1 else 0) | (a & ~b if t & 2 else 0)
            | (a & b if t & 4 else 0))


@lru_cache(None)
def closure(i, j):
    seen = {0, 170, 204, 240}
    todo = list(seen)
    while todo:
        a = todo.pop()
        for b in tuple(seen):
            for t in (i, j):
                for c in (combine(t, a, b), combine(t, b, a)):
                    if c not in seen:
                        todo.append(c)
                        seen.add(c)
    return frozenset(seen)


def evidence(word):
    return sum(1 << (2*(x-1) + (word >> x & 1)) for x in range(1, 8))


def approved(full, kept):
    if full & kept != kept:
        raise ValueError("retained rows must be a subset")
    bad = {w for w in range(0, 256, 2) if evidence(w) & kept == kept
           and evidence(w) & full != full}
    return sum(1 << w for w in range(64)
               if bad.isdisjoint(closure(w & 7, w >> 3)))


def plan(good):
    # First feasible depth wins. Within that budget minimize total work
    # over worlds. A child may use all remaining depth to reduce its total.
    @lru_cache(None)
    def solve(live, left):
        if live & good == live:
            return 0, "Y"
        if not live & good:
            return 0, "N"
        if not left:
            return None
        choices = []
        for q, yes in enumerate(YES):
            low, high = live & ~yes, live & yes
            if not low or not high:
                continue
            a, b = solve(low, left-1), solve(high, left-1)
            if a and b:
                choices.append((live.bit_count()+a[0]+b[0], str(q)+a[1]+b[1]))
        return min(choices, default=None)

    for depth in range(7):
        answer = solve(ALL, depth)
        if answer:
            return dict(depth=depth, total=answer[0], tree=answer[1])
    raise ValueError("exhausted the finite query space")


def freeze():
    keys = [f"{approved(*pair):016x}" for pair in proposals()]
    return dict(keys=keys, policies={k: plan(int(k, 16)) for k in sorted(set(keys))})


if __name__ == "__main__":
    print(json.dumps(freeze(), indent=2, sort_keys=True))
