"""Deterministic synthetic interventions. No model calls or agent traces."""
from collections import Counter
from itertools import product
import json
import sys

BITS = (0, 1)
# Context number = 2 * stipulated action + conflict.
CONTEXTS = tuple(product(BITS, repeat=2))
PROBES = ((1, 0), (0, 1), (1, 1))
FULL = (1 << 12) - 1


def pack(values):
    return sum(int(v) << i for i, v in enumerate(values))


def tables(fact):
    """Construct actual actions in order 00,01,10,11 then index by change signature."""
    by_code = {}
    for table in product(BITS, repeat=4):
        if table[3 * fact] != fact:
            continue
        code = pack(table[2 * (fact ^ r) + (fact ^ b)] != fact for r, b in PROBES)
        by_code[code] = table
    return by_code


TABLES = tuple(tables(f) for f in BITS)


def properties(fact, code):
    t = TABLES[fact][code]
    effect = [t[b] != t[2 + b] for b in BITS]
    return effect[fact], effect[1 - fact], t == (0, 0, 1, 1)


def mechanisms():
    for i in range(4096):
        checks = [properties(f, (i >> (3 * c)) & 7)
                  for c, (f, _) in enumerate(CONTEXTS)]
        yield (i, *(pack(col) for col in zip(*checks)))


def partial():
    for n in range(27):
        # ternary digits from low to high. 0 missing, 1 unchanged, 2 changed
        data = [(n // 3**i) % 3 for i in range(3)]
        survivors = 0
        classes = 0
        for code, t in TABLES[0].items():
            if all(d == 0 or t[2 * r + b] == d - 1
                   for d, (r, b) in zip(data, PROBES)):
                survivors |= 1 << code
                p, q, faithful = properties(0, code)
                # inert / masked / pivotal but unfaithful / follows R
                category = 3 if faithful else 2 if p else int(q)
                classes |= 1 << category
        yield n, survivors, classes


def partitions():
    for labels in product(range(4), repeat=4):
        if tuple(dict.fromkeys(labels)) == tuple(range(len(set(labels)))):
            yield labels


def designs():
    # Count simulated policies by exact disagreement mask. Sum over subsets
    # of the untested positions to count survivors for every probe design.
    for labels in partitions():
        counts = [0] * (FULL + 1)
        for state in product(range(8), repeat=len(set(labels))):
            mismatch = 0
            for c, (f, _) in enumerate(CONTEXTS):
                t = TABLES[f][state[labels[c]]]
                for j, (r, b) in enumerate(PROBES):
                    if t[2 * (f ^ r) + (f ^ b)] != (f ^ r):
                        mismatch |= 1 << (3 * c + j)
            counts[mismatch] += 1
        for bit in range(12):
            for m in range(FULL + 1):
                if m & (1 << bit):
                    counts[m] += counts[m ^ (1 << bit)]
        label = ''.join(map(str, labels))
        for tested in range(FULL + 1):
            yield label, tested, counts[FULL ^ tested]


def timing():
    windows = [(l, h) for l in range(5) for h in range(l, 5)]
    for (lo, hi), (start, end) in product(windows, repeat=2):
        orders = {r < t for r in range(lo, hi + 1) for t in range(start, end + 1)}
        yield lo, hi, start, end, 2 if len(orders) == 2 else int(True in orders)


def summary():
    counts = Counter()
    for _, p, q, f in mechanisms():
        counts["policies"] += 1
        counts["source_faithful"] += bool(f & 1)
        counts["faithful_everywhere"] += f == 15
        counts["pivotal_everywhere"] += p == 15
        counts["pivotal_nowhere"] += p == 0
        counts["inert_everywhere"] += (p | q) == 0
        counts["masked_somewhere"] += bool(q & ~p)
        counts["relevant_everywhere"] += (p | q) == 15
        counts["both_convenient_faithful"] += f & 5 == 5
        counts["both_conflict_faithful"] += f & 10 == 10
        counts["convenient_faithful_conflict_inert"] += f & 5 == 5 and (p | q) & 10 == 0
    minimum = {}
    for label, tested, n in designs():
        if n == 1:
            size = tested.bit_count()
            best, ways = minimum.get(label, (13, 0))
            if size < best:
                minimum[label] = (size, 1)
            elif size == best:
                minimum[label] = (size, ways + 1)
    return dict(mechanisms=dict(counts), minimum_and_ways=minimum,
                class_identified=sum(mask.bit_count() == 1 for _, _, mask in partial()),
                timing=Counter(["no", "before", "unresolved"][row[-1]] for row in timing()))


if __name__ == "__main__":
    if sys.argv[1:] == ["rows"]:
        for grid in (mechanisms, partial, designs, timing):
            for row in grid():
                print(*row)
    else:
        print(json.dumps(summary(), sort_keys=True, indent=2))
