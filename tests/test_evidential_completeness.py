"""REPLIT-002. No network, external agent, fixture download or pytest import."""

from itertools import product
import unittest

from calibration.evidential_completeness.audit import Case, audit, uncovered
from calibration.evidential_completeness.receipts import (
    FIELDS, RECEIPTS, minimal_views, project,
)


def row(name, conforms, *outputs):
    return Case(name, conforms, frozenset(outputs))


class TestEvidence(unittest.TestCase):
    def test_single_omissions_do_not_cover_joint_omission(self):
        single = project(("total",), RECEIPTS[:3])
        self.assertTrue(single.separable)
        both = project(("total",), RECEIPTS[:4])
        self.assertEqual(both.classify((10000,)), "Ambiguous")
        self.assertEqual(len(both.collisions), 1)
        witness = both.collisions[0]
        self.assertEqual((witness.passing_case, witness.failing_case, witness.report),
                         ("correct", "both omitted", (10000,)))

    def test_one_more_field_can_be_enough_under_fixed_scope(self):
        self.assertEqual(minimal_views(RECEIPTS[:4]), [
            ("fee", "discount"), ("fee", "total"), ("discount", "total")
        ])
        self.assertEqual(minimal_views(RECEIPTS), [FIELDS])
        self.assertEqual(project(FIELDS).classify((500, -500, 10000)), "Pass")

    def test_scope_depends_on_what_the_contract_requires(self):
        # In a different contract whose only obligation is the final amount,
        # a receipt with both lines omitted satisfies that obligation.
        total_only = audit(row(name, total == 10000, total)
                           for name, _, (_, _, total) in RECEIPTS)
        self.assertTrue(total_only.separable)
        self.assertEqual(total_only.classify(10000), "Pass")
        self.assertEqual(project(("total",)).classify((10000,)), "Ambiguous")

    def test_new_report_can_break_transfer_without_breaking_separation(self):
        trained = project(FIELDS, RECEIPTS[:3])
        expanded = project(FIELDS, RECEIPTS[:4])
        self.assertTrue(expanded.separable)
        self.assertEqual(uncovered(trained, expanded), {(0, 0, 10000)})
        # Both rules pass the good receipt and reject both single omissions.
        # Only one rejects a new report where both lines are absent.
        for report in trained.good | trained.bad:
            self.assertEqual(report in trained.good, report not in trained.bad)
        self.assertNotIn((0, 0, 10000), trained.good)
        self.assertNotIn((0, 0, 10000), trained.bad)

    def test_transfer_against_all_response_rules(self):
        # A fixed positive control outside the four fault symbols.
        def channel(mask):
            return audit([row("good", True, 4),
                          row("bad", False, *(i for i in range(4) if mask & (1 << i)))])
        for old, new in product(range(1, 16), repeat=2):
            transfers = all((rule & old) or not (rule & new) for rule in range(16))
            self.assertEqual(not uncovered(channel(old), channel(new)), transfers)

    def test_wrong_total_can_survive_perfect_line_items(self):
        self.assertEqual(project(("fee", "discount")).classify((500, -500)), "Ambiguous")
        self.assertEqual(project(FIELDS).classify((500, -500, 9999)), "Fail")

    def test_possible_miss_is_enough_even_when_another_run_detects(self):
        result = audit([row("ok", True, "green", "clean"),
                        row("intermittent", False, "red", "green")])
        self.assertFalse(result.separable)
        self.assertEqual(result.classify("clean"), "Pass")
        self.assertEqual(result.classify("green"), "Ambiguous")
        self.assertEqual(result.classify("red"), "Fail")
        self.assertEqual(result.classify("novel"), "Unmodeled")

    def test_same_label_collisions_are_harmless(self):
        cases = [row("good", True, 1), row("good too", True, 1),
                 row("broken", False, 0), row("also broken", False, 0)]
        self.assertTrue(audit(cases).separable)
        self.assertEqual(audit(cases), audit(reversed(cases)))

    def test_preserve_joint_reports_instead_of_crossing_marginals(self):
        cases = [row("same", True, (0, 0), (1, 1)),
                 row("different", False, (0, 1), (1, 0))]
        self.assertTrue(audit(cases).separable)
        for i in (0, 1):
            self.assertFalse(audit(Case(c.name, c.conforms, frozenset(x[i] for x in c.reports))
                                   for c in cases).separable)

    def test_majority_and_duplicates_cannot_clear_a_collision(self):
        cases = [row(str(i), True, "ok") for i in range(20)]
        self.assertEqual(audit(cases + [row("fault", False, "ok", "ok")])
                         .classify("ok"), "Ambiguous")

    def test_incomplete_inputs_are_rejected(self):
        a, b = row("a", True, 1), row("b", False, 0)
        for cases in ([], [a], [b], [a, a, b], [a, row("b", False)],
                      [a, row("b", False, None)], [a, row(" ", False, 0)],
                      [a, row("b", 0, 1)], [a, Case("b", False, "bad")]):
            with self.assertRaises(ValueError):
                audit(cases)

    def test_all_channels_against_every_binary_decision_rule(self):
        # A mask denotes the reports a rule accepts. Build an oracle by
        # searching rules, without accessing the audit's report sets.
        masks = range(1, 16)
        outputs = {m: frozenset(i for i in range(4) if m & (1 << i)) for m in masks}
        total = exact = 0
        for good, first, second, joint in product(masks, repeat=4):
            possible = any(
                (rule & good) == good and not (rule & first)
                and not (rule & second) and not (rule & joint)
                for rule in range(16)
            )
            result = audit(Case(str(i), i == 0, outputs[m])
                           for i, m in enumerate((good, first, second, joint)))
            self.assertEqual(result.separable, possible, (good, first, second, joint))
            total += 1
            exact += int(possible)
        self.assertEqual(total, 50625)
        self.assertEqual(exact, 4 * 7**3 + 6 * 3**3 + 4)
