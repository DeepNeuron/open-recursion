"""Analyze whitespace-separated idea tags, without inferring the author's history."""
from collections import Counter
from itertools import combinations
import json
import sys


def recurrence(tags):
    """One-based links between successive visits. All equalities follow by chaining."""
    last = {}
    links = []
    for i, tag in enumerate(tags, 1):
        if tag in last:
            links.append((last[tag], i))
        last[tag] = i
    return links


def relations(links):
    counts = dict(separate=0, nested=0, crossing=0, touching=0)
    for (a, b), (c, d) in combinations(sorted(links), 2):
        if b == c:
            counts['touching'] += 1
        elif b < c:
            counts['separate'] += 1
        elif d < b:
            counts['nested'] += 1
        else:
            counts['crossing'] += 1
    return counts


def describe(tags):
    links = recurrence(tags)
    return dict(length=len(tags), returns=links, relations=relations(links))


def compare(x, y):
    if not x or not y:
        raise ValueError("Both accounts need at least one tag")
    result = dict(left=describe(x), right=describe(y))
    if len(x) != len(y):
        return dict(result, aligned=False, common=None, identical=None)
    a, b = map(lambda seq: set(recurrence(seq)), (x, y))
    # Nonempty accounts of unique tags have identical recurrence shapes
    # but no observed return. Do not score an empty union as evidence.
    same_edges = Counter(zip(x, x[1:])) == Counter(zip(y, y[1:]))
    return dict(result, aligned=True, common=sorted(a & b), identical=a == b,
                union_size=len(a | b), transitions_equal=same_edges)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit('usage: python trace.py "a b a c b c" "a c b a b c"')
    print(json.dumps(compare(*(s.split() for s in sys.argv[1:])), indent=2))
