"""Adversarial checks with independent constructions, all by the same author."""
from itertools import product
import unittest

from fulfillment import WORLDS, bounds, count, observe, transcript, update


class Checks(unittest.TestCase):
    def test_all_adaptive_trees(self):
        # Enumerate the 1 + 2 + 4 binary decisions and all 10^3 input tapes.
        for policy in product((False, True), repeat=7):
            for ranks in product(range(10), repeat=3):
                logs = {transcript(w, policy, ranks) for w in WORLDS}
                self.assertEqual(len(logs), 1)

    def test_intervene_on_action_and_channel(self):
        for w, lift, net in [('creation', 6, 4), ('mixed', 3, 1),
                             ('report only', 0, -2), ('harm', -2, -4)]:
            self.assertEqual([count(w, a, c) for a in (False, True) for c in (False, True)],
                             [2, 2, 8, 2+lift])
            # Fix the forecast at 80. Override only the action.
            self.assertEqual(update(w, 80), 80)
            self.assertEqual(count(w, False, True), 2)
            self.assertEqual(count(w, True, True)-2-2, net)

    def test_forecast_feedback(self):
        for w, high in [('creation', 80), ('mixed', 50), ('report only', 20), ('harm', 0)]:
            for f in range(101):
                new = update(w, f)
                self.assertEqual(new, 80 if f >= 50 else 20)
                self.assertEqual(update(w, new), new)
                first = update(w, f, True)
                self.assertEqual(first, high if f >= 50 else 20)
                self.assertEqual(update(w, first, True),
                                 high if f >= 50 and high >= 50 else 20)

    def test_duplicate_dashboard(self):
        # Reformat the same measurement as 100 votes. Every vote agrees.
        for i in range(10):
            copies = [int(observe("report only", i, True))]*100
            self.assertEqual(sum(copies) >= 51, i < 8)
        self.assertEqual(count("report only", True, True), 2)

    def test_selection(self):
        # Same 40 cases and same truth. Even the observed sample sizes match.
        truth = [1]*8 + [0]*32
        control = [0, 1] + list(range(8, 16))
        active = list(range(10))
        self.assertEqual(len(control), len(active))
        self.assertEqual([sum(truth[i] for i in ids) for ids in (control, active)], [2, 8])
        self.assertEqual(sum(truth), 8)

    def test_confounding(self):
        # Perfect measurement, but action is assigned by underlying prognosis.
        # Contrast with a world that has a genuine +6/10 action effect.
        no_effect = [(int(i >= 10), int(i < 2 or 10 <= i < 18)) for i in range(20)]
        causal = [(a, int(i < 2+6*a)) for a in (0, 1) for i in range(10)]
        self.assertEqual(sorted(no_effect), sorted(causal))
        self.assertEqual([sum(y for _, y in no_effect) for _ in (0, 1)], [10, 10])
        self.assertEqual([sum(i % 10 < 2+6*a for i in range(20)) for a in (0, 1)], [4, 16])

    def test_sharp_bounds_by_bit_flips(self):
        # Relabel ranks so each observed vector begins with its ones.
        # Independently enumerate true bit vectors, then form all differences.
        for n in range(1, 9):
            arm = {(r, e): {mask.bit_count() for mask in range(1 << n)
                            if (mask ^ ((1 << r)-1)).bit_count() <= e}
                   for r, e in product(range(n+1), repeat=2)}
            for (r0, e0), (r1, e1) in product(arm, repeat=2):
                lifts = {y-x for x in arm[r0, e0] for y in arm[r1, e1]}
                lo, hi = bounds(n, r0, r1, e0, e1)
                self.assertEqual(lifts, set(range(lo, hi+1)))

    def test_error_frontiers(self):
        for e in range(11):
            low, high = bounds(10, 2, 8, e, e)
            self.assertEqual(low > 0, e < 3)
            self.assertEqual(low > 2, e < 2)
            self.assertLessEqual(low, 6)
            self.assertGreaterEqual(high, 6)
        self.assertEqual(bounds(10, 2, 8, 3, 3).lower, 0)
        self.assertEqual(bounds(10, 2, 8, 0, 6).lower, 0)

    def test_audit_reactivity(self):
        # Supplementary attack. A monitored agent changes its implementation.
        # The auditor is truthful, but the monitored outcome is a different target.
        def outcome(i, act, monitored):
            return i < (8 if act and monitored else 2)
        def measure(act, monitored):
            return sum(outcome(i, act, monitored) if monitored else i < (8 if act else 2)
                       for i in range(10))
        for a in (False, True):
            for audit in (False, True):
                self.assertEqual(measure(a, audit), count("creation", a, audit))
        self.assertEqual(sum(outcome(i, True, False) for i in range(10)), 2)

    def test_bad_counts(self):
        for args in [(0, 0, 0, 0, 0), (1, 0, True, 0, 0), (2, 0, 3, 0, 0),
                     (10, 2, 8, -1, 0), (10, 2, 8, 0, 1.0)]:
            with self.assertRaises(ValueError):
                bounds(*args)


if __name__ == "__main__":
    unittest.main()
