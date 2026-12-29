"""PRE-6809. Enumerate successful policies first, then every encoding of each."""
import itertools as it
import json
import sys
from collections import Counter
from functools import cache

PAIRS = list(it.combinations(range(4), 2))


def relation(labels):
    return sum(1 << i for i, (a, b) in enumerate(PAIRS) if labels[a] == labels[b])


PARTS = [p for p in it.product(range(4), repeat=4)
         if all(a <= 1 + max(p[:i], default=-1) for i, a in enumerate(p))]
RELATIONS = [relation(p) for p in PARTS]
SIZE = dict(zip(RELATIONS, [len(set(p)) for p in PARTS]))
ALL = (1 << len(PARTS)) - 1


@cache
def extends(r):
    """Bit i indicates that partition i distinguishes at least as much as r."""
    return sum(1 << i for i, q in enumerate(RELATIONS) if q & r == q)


@cache
def policies(ms):
    actions = [[a for a in range(3) if m & (1 << a)] for m in ms]
    return frozenset(map(relation, it.product(*actions)))


@cache
def profile(policies_for_panel, protected):
    possible = {p & protected for p in policies_for_panel}
    valid = old = 0
    for rule in possible:
        valid |= extends(rule)
    for policy in policies_for_panel:
        old |= sum(1 << i for i, q in enumerate(RELATIONS)
                   if q & protected & policy == q & protected)
    # A coarsest successful encoding must itself be a policy partition:
    # coalescing all states with identical (challenge, action) stays valid.
    greatest = any(all(r & candidate == r for r in possible) for candidate in possible)
    k = min(SIZE[r] for r in possible)
    count = sum(SIZE[r] == k for r in possible)
    union = 0
    for r in possible:
        union |= r
    kind = 0 if greatest else (2 if union in SIZE else 1)
    return valid, old, k, count, kind


def rows():
    for ms in it.product(range(1, 8), repeat=4):
        for p in range(8):
            protected = relation([(p >> i) & 1 for i in range(4)])
            yield (*ms, p, *profile(policies(ms), protected))


def arms():
    # Index zero is the constant baseline. A missing challenge reads as zero.
    scores = [[0, 0, 0] for _ in range(5)]
    for p, x, y in it.product(range(2), repeat=3):
        for i, (decision, challenge) in enumerate(((0, p), (x, p), (y, p), (x, 0), (y, 0))):
            scores[i][int(x != y)] += decision == y
            scores[i][2] += challenge == p
    return scores


def summary():
    kinds, sizes = Counter(), Counter()
    ambiguous = old_fail = unique_no_coarsest = 0
    for *_, old, k, count, kind in rows():
        kinds[['coarsest', 'nontransitive', 'joint_conflict'][kind]] += 1
        sizes[str(k)] += 1
        ambiguous += count > 1
        unique_no_coarsest += count == 1 and kind != 0
        old_fail += (ALL ^ old).bit_count()
    return dict(arms=arms(), panels=sum(kinds.values()), kinds=kinds,
                minimum_labels=sizes, multiple_minima=ambiguous,
                unique_minimum_without_coarsest=unique_no_coarsest, old_insufficient=old_fail)


if __name__ == '__main__':
    if sys.argv[1:] == ['rows']:
        for row in it.chain(arms(), rows()):
            print(*row)
    else:
        print(json.dumps(summary(), indent=2, sort_keys=True))
