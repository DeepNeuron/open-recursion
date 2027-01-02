"""Offline conformance for the finite preservation problem."""

import unittest
from itertools import combinations, product

from calibration.invariant_selection.select import select


def subsets(pool):
    for size in range(len(pool) + 1):
        yield from map(frozenset, combinations(pool, size))


class InvariantSelection(unittest.TestCase):
    def test_all_nonempty_failure_families_and_contracts_on_three_properties(self):
        pool = frozenset("abc")
        choices = list(subsets(pool))
        checked = 0
        for family in subsets(choices):
            if not family:
                continue
            cases = {str(i): lost for i, lost in enumerate(family)}
            for required in choices:
                checked += 1
                result = select(pool, required, cases)
                # Brute force all preservation sets, independent of row expansion.
                valid = {s for s in choices if required <= s and
                         all(s & lost for lost in family)}
                self.assertEqual(result.bases, {s for s in valid if
                                                not any(t < s for t in valid)})
                self.assertEqual(result.uncovered, {k for k, v in cases.items() if not v})
                if not valid:
                    self.assertIsNone(result.forced)
                    continue
                self.assertEqual(result.forced, {x for x in pool - required
                                                 if {x} in family})
                for basis in result.bases:
                    for x in basis - required:
                        self.assertTrue(any(basis & row == {x} for row in family))
        self.assertEqual(checked, 2040)

    def test_csv_consumer(self):
        # The importer takes the first field verbatim. Generate failures by
        # running all eight variants, without supplying a hand-labeled table.
        customer = {"id": "007", "name": "Ada"}
        properties = ("source order", "projection", "exact ID")
        cases = {}
        for stable, project, exact in product((False, True), repeat=3):
            columns = ("id", "name") if stable else ("name", "id")
            record = dict(customer)
            if not exact:
                record["id"] = str(int(record["id"]))
            first = record["id" if project else columns[0]]
            if first != customer["id"]:
                flags = (stable, project, exact)
                cases[str(flags)] = frozenset(p for p, ok in zip(properties, flags) if not ok)
        self.assertEqual(len(cases), 5)
        result = select(frozenset(properties), frozenset(), cases)
        self.assertEqual(result.forced, {"exact ID"})
        self.assertEqual(result.bases, {frozenset(("exact ID", alternative))
                                        for alternative in properties[:2]})

    def test_promises_survive_even_when_no_case_mentions_them(self):
        result = select(frozenset("abc"), frozenset("c"), {"failure": frozenset("ab")})
        self.assertEqual(result.bases, {frozenset("ac"), frozenset("bc")})
        self.assertEqual(result.forced, set())

    def test_promise_already_prevents_the_failure(self):
        r = select(frozenset("ab"), frozenset("a"), {"failure": frozenset("ab")})
        self.assertEqual(r.bases, {frozenset("a")})

    def test_no_plan_is_different_from_no_forced_property(self):
        r = select(frozenset("a"), frozenset("a"),
                   {"drift": frozenset(), "drop": frozenset(), "known": frozenset("a")})
        self.assertFalse(r.bases)
        self.assertIsNone(r.forced)
        self.assertEqual(r.uncovered, {"drop", "drift"})

    def test_smallest_plan_can_hide_a_valid_alternative(self):
        r = select(frozenset("abc"), frozenset(),
                   {"one": frozenset("ab"), "two": frozenset("ac")})
        self.assertEqual(r.bases, {frozenset("a"), frozenset("bc")})
        self.assertFalse(r.forced)

    def test_new_caller_changes_selection(self):
        pool = frozenset("ab")
        cases = {"old": pool}
        self.assertFalse(select(pool, frozenset(), cases).forced)
        cases["direct reader"] = frozenset("a")
        self.assertEqual(select(pool, frozenset(), cases).forced, {"a"})

    def test_duplicate_dominated_and_reordered_cases(self):
        pool = frozenset("abc")
        cases = {"one": frozenset("ab")}
        extra = {"two": pool, "three": cases["one"]}
        self.assertEqual(select(pool, frozenset(), cases), select(pool, frozenset(), extra | cases))

    def test_missing_or_invalid_evidence(self):
        pool = frozenset("ab")
        for cases in ({}, {"": pool}, {"case": frozenset("z")}, {"case": "ab"},
                      {"case": frozenset({" "})}):
            with self.assertRaises((TypeError, ValueError)):
                select(pool, frozenset(), cases)
        with self.assertRaises(ValueError):
            select(pool, frozenset("z"), {"case": pool})
