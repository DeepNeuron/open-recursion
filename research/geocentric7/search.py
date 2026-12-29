"""Exact decision-tree search on 4 x 4 reference profiles, including one lie."""
from functools import cache
from itertools import combinations, product
import json

PROFILES = tuple(product(range(4), repeat=2))
ALL = (1 << len(PROFILES)) - 1
# Query column j tests ratio > gap[j] within one of the two resettable contexts.
MASKS = tuple(sum(1 << i for i, r in enumerate(PROFILES) if r[epoch] > j)
              for epoch in range(2) for j in range(3))


def branches(clean, spent, j):
    for keep in (ALL ^ MASKS[j], MASKS[j]):
        yield clean & keep, (spent & keep) | (clean & ~keep)


@cache
def tree(clean, spent, left):
    """A clean candidate can still lie once. A spent one must tell the truth."""
    union = clean | spent
    if union.bit_count() <= 1:
        return union.bit_length() - 1
    if clean.bit_count() * (left+1) + spent.bit_count() > 2**left:
        return None
    for j in (1, 4, 0, 2, 3, 5):
        answers = []
        for a, b in branches(clean, spent, j):
            child = tree(a, b, left-1)
            if child is None:
                break
            answers.append(child)
        else:
            return (j, *answers)
    return None


def replay(policy, profile, corrupt=-1):
    depth = 0
    while isinstance(policy, tuple):
        j, no, yes = policy
        response = (PROFILES[profile][j//3] > j % 3) ^ (depth == corrupt)
        policy = yes if response else no
        depth += 1
    return policy, depth


def solve(lies):
    state = (ALL, 0) if lies else (0, ALL)
    for d in range(19):
        policy = tree(*state, d)
        if policy is not None:
            checks = [replay(policy, i, t) for i in range(16)
                      for t in range(-1, d if lies else 0)]
            if any(replay(policy, i, t)[0] != i for i in range(16)
                   for t in range(-1, d if lies else 0)):
                raise ValueError("incorrect certificate")
            return dict(depth=d, policy=policy, checks=len(checks))
    raise ValueError("no policy")


def fixed():
    # Each singleton difference forces its own query to occur at least 2e+1 times.
    distances = {}
    for x, y in combinations(range(16), 2):
        diff = tuple(i for i, m in enumerate(MASKS) if ((m >> x) ^ (m >> y)) & 1)
        distances[diff] = distances.get(diff, 0) + 1
    assert () not in distances
    return [distances[(j,)] for j in range(6)]


if __name__ == "__main__":
    print(json.dumps(dict(clean=solve(0), one_error=solve(1),
                          single_differences=fixed()), separators=(",", ":")))
