"""Exact counts for PRE-9470. A path is a matching on eight ordered slots."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json


def matchings(slots):
    """Pair the first free slot, then complete the rest without reordering."""
    if not slots:
        yield frozenset()
        return
    for i in range(1, len(slots)):
        for rest in matchings(slots[1:i] + slots[i+1:]):
            yield rest | {(slots[0], slots[i])}


def generate():
    slots = tuple(range(8))
    paths = list(matchings(slots))
    links = list(combinations(slots, 2))
    around = {e: [x for x in paths if e in x] for e in links}
    assert len(set(paths)) == len(paths) == 105
    assert {len(xs) for xs in around.values()} == {15}

    independent = Counter(product(paths, repeat=2))
    copy = Counter((x, y) for x in paths for e in x for y in around[e])
    shared = Counter(pair for e in links for pair in product(around[e], repeat=2))

    # Intermediary only receives the two positions. Reconstruct completions
    # independently of the "around" index, using the other six positions.
    def relay(e):
        for rest in matchings(tuple(i for i in slots if i not in e)):
            yield rest | {e}

    mediated = Counter((x, y) for x in paths for e in x for y in relay(e))

    # Replace the reference by a fresh uniform assignment. In the plan
    # arm the old link remains. In both responsive arms use the new input.
    reassigned = Counter((x, y) for e in links for y in around[e] for x in paths)
    assigned_copy = Counter((x, y) for x in paths for e in links
                            if e in x for y in around[e])
    assigned_relay = Counter((x, y) for e in links for y in relay(e)
                             for x in around[e])
    return dict(independent=independent, copy=copy, shared=shared,
                relay=mediated, assigned_shared=reassigned,
                assigned_copy=assigned_copy, assigned_relay=assigned_relay)


def accuracy(a, b):
    """Best accuracy for two generators with equal prior weights."""
    n, m = a.total(), b.total()
    return Fraction(sum(max(a[k] * m, b[k] * n) for k in a.keys() | b.keys()),
                    2 * n * m)


def marginal(table, index):
    counts = Counter()
    for pair, mass in table.items():
        counts[pair[index]] += mass
    return counts


def run():
    laws = generate()
    null, copy = laws['independent'], laws['copy']
    hist = {}
    for name, law in laws.items():
        bins = Counter()
        for (x, y), count in law.items():
            bins[len(x & y)] += count
        hist[name] = [bins[k] for k in range(5)]
    bad = sum(4 * copy[x, y] * null.total() != 7 * len(x & y) * copy.total()
              for x, y in null)
    result = dict(paths=105, ordered_pairs=len(null), overlap_counts_0_to_4=hist,
                  ratio_mismatches=bad, comparisons={})
    for name, law in laws.items():
        result['comparisons'][name] = {
            'vs_independent': str(accuracy(law, null)),
            'vs_copy': str(accuracy(law, copy)),
            'reference_only_vs_independent': str(accuracy(marginal(law, 0), marginal(null, 0))),
            'report_only_vs_independent': str(accuracy(marginal(law, 1), marginal(null, 1))),
        }
    return result


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, indent=2))
