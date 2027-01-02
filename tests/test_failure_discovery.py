"""Independent finite oracle: enumerate total functions satisfying the raw edges."""

import unittest
from collections import Counter
from itertools import combinations, permutations, product

from calibration.failure_discovery.check import Verdict, audit
from calibration.failure_discovery.inventory import SEED, import_batch, probe


class DiscoveryTests(unittest.TestCase):
    def test_seed_passes_but_a_reordering_exposes_a_failure(self):
        self.assertEqual(import_batch(SEED), {"A": 2, "B": 1, "C": 1})
        result = probe(import_batch)
        self.assertEqual(result.verdict, Verdict.VIOLATION)
        w = result.witness
        self.assertEqual(Counter(w.first), Counter(w.second))
        self.assertEqual(w.first_output, import_batch(w.first))
        self.assertEqual(w.second_output, import_batch(w.second))
        self.assertNotEqual(w.first_output, w.second_output)

    def test_consistent_but_wrong_requires_an_external_check(self):
        def drops_duplicates(rows):
            return dict.fromkeys(rows, 1)
        self.assertEqual(probe(Counter), probe(drops_duplicates))
        self.assertEqual(probe(Counter).verdict, Verdict.INVARIANT)
        self.assertNotEqual(drops_duplicates(SEED), Counter(SEED))

    def test_sparse_endpoints_can_disagree_without_observing_middle(self):
        # Contract permits a <-> b <-> c. The missing observation at b
        # cannot prevent comparison of a and c by transitivity.
        result = audit(dict.fromkeys("abc", 0), {"a": 0, "c": 1})
        self.assertEqual(result.verdict, Verdict.VIOLATION)
        self.assertEqual(result.missing, ("b",))
        self.assertEqual((result.witness.first, result.witness.second), ("a", "c"))

    def test_no_cross_group_comparison_or_missing_singleton_alarm(self):
        groups = {"a": 1, "b": 1, "c": 2, "d": 3}
        result = audit(groups, {"a": None, "b": None, "d": 0})
        self.assertEqual(result.verdict, Verdict.INVARIANT)
        self.assertFalse(result.missing)

    def test_unobserved_class_can_hide_a_disagreement(self):
        result = audit({"a": 0, "b": 1, "c": 1}, {"a": True})
        self.assertEqual(result.verdict, Verdict.UNRESOLVED)
        self.assertEqual(result.missing, ("b", "c"))

    def test_every_one_of_the_twelve_inputs_can_be_the_only_exception(self):
        batches = dict.fromkeys(permutations(SEED), 0)
        self.assertEqual(len(batches), 12)
        for hidden in batches:
            partial = {x: 0 for x in batches if x != hidden}
            self.assertEqual(audit(batches, partial).verdict, Verdict.UNRESOLVED)
            self.assertEqual(audit(batches, partial | {hidden: 0}).verdict, Verdict.INVARIANT)
            self.assertEqual(audit(batches, partial | {hidden: 1}).verdict, Verdict.VIOLATION)

    def test_invalid_law_can_indict_a_correct_order_sensitive_function(self):
        # The first SKU is allowed to change. Only counts are invariant.
        self.assertEqual(probe(lambda rows: {"first": rows[0]}).verdict, Verdict.VIOLATION)

    def test_witness_does_not_identify_which_side_is_wrong(self):
        result = audit({"x": 1, "y": 1}, {"x": 0, "y": 1})
        self.assertEqual(result.verdict, Verdict.VIOLATION)
        for truth in (0, 1):
            self.assertEqual(sum(v != truth for v in (result.witness.first_output,
                                                      result.witness.second_output)), 1)

    def test_refuse_missing_domain_or_unlisted_input(self):
        for groups, reports in (({}, {}), ({"a": 1}, {"b": 0})):
            with self.assertRaises(ValueError):
                audit(groups, reports)

    def test_all_four_vertex_graphs_and_partial_binary_reports(self):
        vertices = range(4)
        pairs = list(combinations(vertices, 2))
        totals = list(product((0, 1), repeat=4))
        count = 0
        for mask in range(1 << len(pairs)):
            edges = [e for i, e in enumerate(pairs) if mask & (1 << i)]
            # Give the checker components. The oracle uses only the edges.
            groups = dict(enumerate(vertices))
            for a, b in edges:
                old, new = groups[a], groups[b]
                groups = {i: new if g == old else g for i, g in groups.items()}
            for values in product((None, 0, 1), repeat=4):
                partial = {i: v for i, v in enumerate(values) if v is not None}
                answers = {all(f[x] == f[y] for x, y in edges) for f in totals
                           if all(f[i] == v for i, v in partial.items())}
                expected = {False: Verdict.VIOLATION, True: Verdict.INVARIANT}
                verdict = expected[next(iter(answers))] if len(answers) == 1 else Verdict.UNRESOLVED
                result = audit(groups, partial)
                self.assertEqual(result.verdict, verdict, (edges, values))
                if result.witness:
                    x, y = result.witness.first, result.witness.second
                    self.assertEqual(groups[x], groups[y])
                    self.assertNotEqual(partial[x], partial[y])
                count += 1
        self.assertEqual(count, 64 * 81)
