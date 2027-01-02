"""REPLIT-001. Run with unittest or pytest. See README for cross-checking Lean."""

import unittest
from itertools import product

from calibration.verified_completion.check import Row, Scope, Status, audit

HEAD = Scope("h1", "checkout@1")
OLD_HEAD = Scope("h0", HEAD.revision)
OLD_REV = Scope(HEAD.head, "checkout@0")
PROOFS = ("P1", "P2")
A, B = (Row(HEAD, p, Status.PASS) for p in PROOFS)
FAIL = Row(HEAD, "P2", Status.FAIL)
BLOCKED = Row(HEAD, "P2", Status.BLOCKED)
UNRUN = Row(HEAD, "P2", Status.UNRUN)


def check(*rows):
    return audit(HEAD, PROOFS, rows)


class VerificationTests(unittest.TestCase):
    def test_identical_statuses_distinct_coverage(self):
        complete, duplicate = (A, B), (A, A)
        self.assertEqual([x.status for x in complete], [x.status for x in duplicate])
        self.assertEqual(check(*complete).verdict, "Pass")
        self.assertEqual(check(*duplicate).missing, {"P2"})
        self.assertEqual(check(*duplicate).verdict, "Unknown")

    def test_one_requirement_can_need_two_different_proofs(self):
        # P1 = response observed, P2 = persisted state observed for the same action.
        self.assertEqual(check(A).verdict, "Unknown")
        self.assertEqual(audit(HEAD, ("P1",), (A,)).verdict, "Pass")
        self.assertEqual(check(A, A, B).verdict, "Pass")

    def test_old_pass_cannot_fill_a_gap_and_old_fail_cannot_poison(self):
        for scope in (OLD_HEAD, OLD_REV, Scope("h1", "different-contract@1")):
            with self.subTest(scope=scope):
                stale = Row(scope, "P2", Status.PASS)
                self.assertEqual(check(A, stale).missing, {"P2"})
                self.assertEqual(check(A, stale).verdict, "Unknown")
                self.assertEqual(check(A, B, Row(scope, "P2", Status.FAIL)).verdict, "Pass")

    def test_partial_is_not_a_counterexample(self):
        result = check(BLOCKED, Row(HEAD, "P1", Status.UNRUN))
        self.assertEqual(result.blocked, {"P2"})
        self.assertEqual(result.unrun, {"P1"})
        self.assertFalse(result.failed)
        self.assertEqual(result.verdict, "Unknown")
        self.assertEqual(check(A, B, BLOCKED).verdict, "Unknown")
        self.assertEqual(check(A, UNRUN).verdict, "Unknown")

    def test_unresolved_failure_survives_reordering_and_other_gaps(self):
        for rows in ((A, B, FAIL), (FAIL, A, B), (A, FAIL, B, B)):
            result = check(*rows)
            self.assertEqual(result.conflicting, {"P2"})
            self.assertEqual(result.verdict, "Fail")
        self.assertEqual(check(FAIL).verdict, "Fail")
        self.assertEqual(check(FAIL).missing, {"P1"})
        self.assertFalse(check(FAIL).conflicting)

    def test_extra_proof_neither_substitutes_nor_vetoes(self):
        extra = Row(HEAD, "P3", Status.PASS)
        self.assertEqual(check(A, extra).verdict, "Unknown")
        self.assertEqual(check(A, B, Row(HEAD, "P3", Status.FAIL)).verdict, "Pass")

    def test_same_visible_report_opposite_full_report_verdicts(self):
        histories = ((A, B), (A, B, FAIL))
        self.assertEqual(histories[0][:2], histories[1][:2])
        self.assertEqual([check(*h).verdict for h in histories], ["Pass", "Fail"])

    def test_invalid_target_is_not_a_vacuous_pass(self):
        for ids in ((), (" ",), ("P1", "P1")):
            with self.assertRaises(ValueError):
                audit(HEAD, ids, (A,))
        with self.assertRaises(ValueError):
            audit(Scope("", "rev"), PROOFS, (A, B))
        with self.assertRaises(ValueError):
            check(A, B, Row(HEAD, "P2", "pass"))
        self.assertEqual(check().verdict, "Unknown")

    def test_bounded_reports_against_direct_oracle(self):
        alphabet = [Row(HEAD, p, s) for p in PROOFS for s in Status]
        alphabet += [
            Row(scope, p, s)
            for scope, p in ((OLD_HEAD, "P2"), (OLD_REV, "P2"), (HEAD, "P3"))
            for s in (Status.PASS, Status.FAIL)
        ]
        count = 0
        for n in range(4):
            for rows in product(alphabet, repeat=n):
                # For this fixed contract the only admissible current required
                # observations are A and B, and both must occur.
                relevant = {r for r in rows if r.scope == HEAD and r.proof in PROOFS}
                if any(r.status == Status.FAIL for r in relevant):
                    expected = "Fail"
                elif relevant == {A, B}:
                    expected = "Pass"
                else:
                    expected = "Unknown"
                self.assertEqual(check(*rows).verdict, expected, rows)
                count += 1
        self.assertEqual(count, 2955)
