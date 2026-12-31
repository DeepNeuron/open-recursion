"""Exploratory comparison counts for narrower claims on the registered witness."""

from itertools import combinations

from .boundary import QUERIES, RULES, identify, name, permits, viability, witness


def conclusions(rule):
    _, one = viability(rule, 1)
    _, two = viability(rule, 2)
    excluded = 6 not in one
    profile = (
        "trade B" in one.get(0, [])
        and 4 in one
        and permits(rule, 6)
        and excluded
        and "trade B" in two.get(4, [])
        and "trade B" not in two.get(1, [])
    )
    return excluded, profile


def shortest(target, counterexamples):
    for size in range(len(QUERIES) + 1):
        certs = [
            qs for qs in combinations(QUERIES, size)
            if all(any(permits(target, q) != permits(other, q) for q in qs)
                   for other in counterexamples)
        ]
        if certs:
            return certs
    raise ValueError("target does not satisfy claim")


def check():
    target, _ = identify(witness)
    answers = {r: conclusions(r) for r in RULES}
    for i, (claim, expected) in enumerate([
        ("exclude", (3, 12)), ("full trade profile", (3, 6, 9, 12)),
    ]):
        certs = shortest(target, [r for r in RULES if not answers[r][i]])
        if certs != [expected]:
            raise AssertionError((claim, certs))
        compatible = [r for r in RULES if all(permits(r, q) == permits(target, q)
                                               for q in expected)]
        print(claim, [name(q) for q in expected], len(compatible), "rules remain")


if __name__ == "__main__":
    check()
