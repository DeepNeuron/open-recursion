"""Compare inference with a separate enumerator of ordered set partitions."""

import unittest
from itertools import permutations, product

from calibration.invariant_discovery.discover import discover


def models(items):
    # Generate every dense key assignment, including orders with ties.
    for keys in product(range(len(items)), repeat=len(items)):
        if set(keys) == set(range(max(keys) + 1)):
            yield tuple(frozenset(x for x, k in zip(items, keys) if k == i)
                        for i in range(max(keys) + 1))


def emit(blocks, batch):
    # Independent oracle: concatenate each block's input subsequence.
    return tuple(x for block in blocks for x in batch if x in block)


class InvariantDiscovery(unittest.TestCase):
    def test_single_sorted_fixture_cannot_choose_a_rule(self):
        seed = ("Alpha", "Beta", "Gamma")
        options = [m for m in models(seed) if emit(m, seed) == seed]
        self.assertEqual(len(options), 4)
        self.assertEqual(len({emit(m, seed[::-1]) for m in options}), 4)

    def test_two_probes_even_with_unordered_keys(self):
        seed = tuple("ABCD")
        groups = (frozenset("BD"), frozenset("AC"))
        calls = []

        def observe(batch):
            calls.append(batch)
            return emit(groups, batch)

        self.assertEqual(discover(seed, observe), groups)
        self.assertEqual(calls, [seed, seed[::-1]])

    def test_all_models_and_start_orders_through_five_items(self):
        total = 0
        for n, expected in enumerate((1, 3, 13, 75, 541), 1):
            items = tuple("ABCDE"[:n])
            library = list(models(items))
            self.assertEqual(len(library), expected)
            for groups in library:
                for seed in permutations(items):
                    self.assertEqual(discover(seed, lambda b: emit(groups, b)), groups)
                    total += 1
        self.assertEqual(total, 1 + 6 + 78 + 1800 + 64920)

    def test_all_response_pairs_on_four_items(self):
        seed = tuple("ABCD")
        valid = {(emit(m, seed), emit(m, seed[::-1])): m for m in models(seed)}
        self.assertEqual(len(valid), 75)
        for pair in product(permutations(seed), repeat=2):
            observe = {seed: pair[0], seed[::-1]: pair[1]}.__getitem__
            if pair in valid:
                self.assertEqual(discover(seed, observe), valid[pair])
            else:
                with self.assertRaisesRegex(ValueError, "no fixed stable"):
                    discover(seed, observe)

    def test_only_opposites_work_for_all_models(self):
        seed = tuple("ABCD")
        library = list(models(seed))
        for x, y in product(permutations(seed), repeat=2):
            pairs = {(emit(m, x), emit(m, y)) for m in library}
            self.assertEqual(len(pairs) == len(library), y == x[::-1])

    def test_nonreverse_can_still_settle_a_particular_case(self):
        # Constant output CBA on ABC already forces three strict ranks.
        seed = tuple("ABC")
        matches = [m for m in models(seed) if emit(m, seed) == seed[::-1]]
        self.assertEqual(len(matches), 1)

    def test_model_escape_even_when_both_probes_fit(self):
        seed = tuple("ABC")
        third = tuple("BAC")

        def special(batch):
            return batch if batch == third else tuple(sorted(batch))

        inferred = discover(seed, special)
        self.assertEqual(inferred, discover(seed, sorted))
        self.assertNotEqual(emit(inferred, third), special(third))

    def test_swapping_ties_against_input_is_not_a_stable_sort(self):
        with self.assertRaisesRegex(ValueError, "no fixed stable"):
            discover(tuple("ABC"), lambda b: b[::-1])

    def test_no_silent_drops_duplicates_or_extraneous_ids(self):
        for seed in ((), ("a", "a")):
            with self.assertRaises(ValueError):
                discover(seed, lambda b: b)
        for result in (("A",), ("A", "A"), ("A", "C"), ("A", "B", "B")):
            with self.assertRaisesRegex(ValueError, "permutation"):
                discover(("A", "B"), lambda b: result)
