"""All functions on one 12-input class with two possible observable counts."""

from collections import Counter
from itertools import permutations, product

from .check import Verdict
from .inventory import SEED, probe


def main():
    batches = list(dict.fromkeys(permutations(SEED)))
    counts = Counter()
    for outputs in product((1, 2), repeat=len(batches)):
        table = dict(zip(batches, outputs, strict=True))
        # Only the evaluator sees the table. The probe sees one result per call.
        result = probe(lambda batch: {"A": table[batch], "B": 1, "C": 1})
        seed_passes = table[SEED] == 2
        invariant = result.verdict == Verdict.INVARIANT
        if (seed_passes and invariant) != all(value == 2 for value in outputs):
            raise AssertionError((table, result))
        counts[seed_passes, result.verdict.value] += 1
    for (seed_passes, verdict), n in sorted(counts.items()):
        print(f"seed passes={seed_passes}, {verdict}: {n}")


if __name__ == "__main__":
    main()
