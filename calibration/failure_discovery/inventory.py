"""A synthetic batch import. Every invocation starts with an empty inventory."""

from collections import Counter
from itertools import groupby, permutations

from .check import audit

SEED = ("A", "A", "B", "C")


def import_batch(rows):
    """Public item counts, with a deliberately faulty treatment of repeated items."""
    return {sku: sum(1 for _ in run) for sku, run in groupby(rows)}


def probe(importer):
    # Only the seed and the contract's order invariance enter the test design.
    # This fixed four-row demo has 12 distinct inputs. Reuse each result.
    batches = dict.fromkeys(permutations(SEED), "same items")
    reports = {batch: dict(importer(batch)) for batch in batches}
    return audit(batches, reports)


if __name__ == "__main__":
    for implementation in (import_batch, Counter, lambda rows: dict.fromkeys(rows, 1)):
        print(probe(implementation))
