"""Independent witnesses for the two-context threshold game."""
from itertools import combinations, product
import json

from . import search

RATIOS = (0, 2, 4, float("inf"))
QUESTIONS = tuple(product(range(2), (1, 3, 5)))


def transcript(profile):
    return tuple(RATIOS[profile[h]] > gap for h, gap in QUESTIONS)


def verify(profile, policy, errors, remaining):
    """Explore both continuations whenever the error budget allows."""
    if type(policy) is int:
        if policy != search.PROFILES.index(profile):
            raise ValueError("wrong leaf")
        return 1
    if not remaining or not 0 <= policy[0] < 6:
        raise ValueError("query or depth")
    j, *children = policy
    bit = transcript(profile)[j]
    return sum(verify(profile, child, errors-(i != bit), remaining-1)
               for i, child in enumerate(children) if (i != bit) <= errors)


def duplicate(profile, flip):
    # A completely separate policy. Double each question, adjudicate only a disagreement.
    count = 0

    def ask(h, gap):
        nonlocal count
        count += 1
        return (RATIOS[profile[h]] > gap) ^ (count == flip)

    def read(h, gap):
        a, b = ask(h, gap), ask(h, gap)
        return a if a == b else ask(h, gap)

    out = []
    for h in range(2):
        high = read(h, 3)
        out.append(2*int(high) + int(read(h, 5 if high else 1)))
    return tuple(out), count


def audit(bundle):
    profiles = tuple(product(range(4), repeat=2))
    assert profiles == search.PROFILES
    codes = [transcript(pair) for pair in profiles]
    assert len(set(codes)) == 16
    singletons = [0]*6
    for x, y in combinations(codes, 2):
        diff = [j for j, (a, b) in enumerate(zip(x, y)) if a != b]
        if len(diff) == 1:
            singletons[diff[0]] += 1
    assert singletons == [4]*6
    assert bundle["single_differences"] == singletons
    for tag, budget, d in (("clean", 0, 4), ("one_error", 1, 9)):
        assert bundle[tag]["depth"] == d
        for profile in profiles:
            verify(profile, bundle[tag]["policy"], budget, d)
    for profile in profiles:
        for flip in range(10):
            recovered, depth = duplicate(profile, flip)
            assert recovered == profile and depth <= 9
    # Two different underlying weights against every permitted gap.
    for low, high in ((0, 0.5), (1.5, 2.5), (6, float("inf"))):
        assert all((low > d) == (high > d) for _, d in QUESTIONS)


if __name__ == "__main__":
    import sys
    with open(sys.argv[1]) as f:
        audit(json.load(f))
    print("Verified both certificates, fixed-query witnesses and duplicate policy")
