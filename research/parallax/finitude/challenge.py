"""Independent finite reference: enumerate every partition, never merge two nodes."""

from itertools import combinations, product

from .infer import Claim, audit

WORDS = ("", "a", "b", "aa", "ab", "ba", "bb")
PAIRS = tuple(combinations(range(len(WORDS)), 2))


def partitions(labels=(0,)):
    if len(labels) == len(WORDS):
        yield labels
        return
    for k in range(max(labels) + 2):
        yield from partitions((*labels, k))


def tables():
    """One row per realizable assignment on the full depth-two tree."""
    for labels in partitions():
        edges = {}
        for j in range(1, len(WORDS)):
            key = (labels[(j - 1) // 2], (j - 1) % 2)
            if edges.setdefault(key, labels[j]) != labels[j]:
                break
        else:
            size = len(set(labels))
            answers = tuple(labels[i] == labels[j] for i, j in PAIRS)
            # Bit masks index full-tree partitions with a given reading.
            yield answers, size if len(edges) == 2 * size else None


def run():
    universe = tuple(tables())
    masks = {(k, b): sum(1 << j for j, (answers, _) in enumerate(universe)
                        if answers[k] == b)
             for k in range(len(PAIRS)) for b in (False, True)}
    all_bits = (1 << len(universe)) - 1
    by_size = {n: sum(1 << j for j, (_, size) in enumerate(universe) if size == n)
               for n in (None, *range(1, len(WORDS) + 1))}
    counts = {}
    for width in range(4):
        for keys in combinations(range(len(PAIRS)), width):
            for bits in product((False, True), repeat=width):
                for faults, grouped in ((0, False), (1, False), (1, True)):
                    sources, compatible = {}, {}
                    for k, bit in zip(keys, bits, strict=True):
                        i, j = PAIRS[k]
                        s = str(i if grouped else k)
                        sources[s] = sources.get(s, ()) + (Claim(WORDS[i], WORDS[j], bit),)
                        compatible[s] = compatible.get(s, all_bits) & masks[k, bit]
                    # Track partitions with zero or at most one bad source.
                    clean = one = all_bits
                    for ok in compatible.values():
                        one = (one & ok) | clean
                        clean &= ok
                    live = one if faults else clean
                    if not live:
                        want = ("inconsistent", None)
                    elif live & by_size[None]:
                        want = ("undetermined", None)
                    else:
                        want = ("finite", max(n for n, mask in by_size.items() if live & mask))
                    got = audit("ab", sources, faults)
                    if (got.verdict, got.upper) != want:
                        raise AssertionError((sources, faults, got, want))
                    counts[want] = counts.get(want, 0) + 1
    return len(universe), counts


if __name__ == "__main__":
    print(run())
