"""Offline examples and a possible-world oracle for consequence discovery."""

import csv
import unittest
from itertools import product

from calibration.consequence_discovery.discover import Record, discover


def extensions(pair):
    return [a and not b for a, b in product((False, True), repeat=2)
            if (pair[0] is None or pair[0] == a) and (pair[1] is None or pair[1] == b)]


def reachable_worlds(known, complete):
    # Enumerate actual graphs on a, b and one unlisted consumer. Close by
    # fixed point independently of the implementation's queue and paths.
    nodes = "abx"
    edges = list(product(nodes, repeat=2))
    for flags in product((False, True), repeat=len(edges)):
        actual = {e for e, used in zip(edges, flags) if used}
        if not known <= actual or any(u in complete for u, v in actual - known):
            continue
        reached = {"a"}
        for _ in nodes:
            reached |= {v for u, v in actual if u in reached}
        yield frozenset(reached)


class ConsequenceDiscovery(unittest.TestCase):
    def test_all_two_node_records_with_an_unlisted_third_node(self):
        edges = list(product("ab", repeat=2))
        readings = list(product((None, False, True), repeat=2))
        checked = 0
        for flags in product((False, True), repeat=len(edges)):
            known = {e for e, used in zip(edges, flags) if used}
            for closed in product((False, True), repeat=2):
                complete = {n for n, flag in zip("ab", closed) if flag}
                worlds = set(reachable_worlds(known, complete))
                for a, b in product(readings, repeat=2):
                    rows = {n: Record(tuple(sorted(v for u, v in known if u == n)),
                                      n in complete, *pair)
                            for n, pair in zip("ab", (a, b))}
                    verdicts = set()
                    for outcomes in product(extensions(a), extensions(b), (False, True)):
                        failed = {n for n, bad in zip("abx", outcomes) if bad}
                        verdicts.update(bool(failed & reached) for reached in worlds)
                    expected = {frozenset({True}): "regression", frozenset({False}): "excluded",
                                frozenset({False, True}): "unresolved"}[frozenset(verdicts)]
                    self.assertEqual(discover("a", rows).verdict, expected, rows)
                    checked += 1
        self.assertEqual(checked, 5184)

    def test_indirect_csv_reader(self):
        # Both files are valid and the archive copies bytes unchanged.
        old, new = "007,Ada", "Ada,007"
        def imports_id(line):
            return next(csv.reader([line]))[0] == "007"

        rows = {"export": Record(("archive",), True, True, True),
                "archive": Record((), False, True, True)}
        self.assertEqual(discover("export", rows).open_links, ("archive",))
        self.assertEqual(discover("export", rows).verdict, "unresolved")
        rows["archive"] = Record(("monthly import",), True, True, True)
        rows["monthly import"] = Record((), True, imports_id(old), imports_id(new))
        result = discover("export", rows)
        self.assertEqual(result.verdict, "regression")
        self.assertEqual(result.witnesses, (("export", "archive", "monthly import"),))

    def test_open_inventory_can_hide_regression_or_be_harmless(self):
        seen = {"a": Record((), False, True, True)}
        self.assertEqual(discover("a", seen).verdict, "unresolved")
        for after, expected in ((True, "excluded"), (False, "regression")):
            actual = {"a": Record(("x",), True, True, True),
                      "x": Record((), True, True, after)}
            self.assertEqual(discover("a", actual).verdict, expected)

    def test_old_failure_is_not_a_regression(self):
        for pair in ((False, False), (False, None), (None, True)):
            self.assertEqual(discover("a", {"a": Record((), True, *pair)}).verdict, "excluded")

    def test_missing_endpoint_is_an_open_question(self):
        r = discover("a", {"a": Record(("b",), True, True, True)})
        self.assertEqual(r.verdict, "unresolved")
        self.assertEqual(r.uncertain_outcomes, ("b",))
        self.assertEqual(r.open_links, ("b",))
        self.assertEqual(discover("a", {}).verdict, "unresolved")

    def test_unknown_baseline_alone_blocks_attribution(self):
        r = discover("a", {"a": Record((), True, None, False)})
        self.assertEqual(r.verdict, "unresolved")
        self.assertEqual(r.open_links, ())
        self.assertEqual(r.uncertain_outcomes, ("a",))

    def test_cycles_shortest_paths_and_simultaneous_gaps(self):
        rows = {"a": Record(("b", "b", "c", "z"), True, True, True),
                "b": Record(("a", "c"), False, True, False),
                "c": Record((), True, True, False)}
        r = discover("a", rows)
        self.assertEqual(r.verdict, "regression")
        self.assertEqual(r.witnesses, (("a", "b"), ("a", "c")))
        self.assertEqual(r.open_links, ("b", "z"))
        self.assertEqual(r.uncertain_outcomes, ("z",))

    def test_unreachable_failure_does_not_change_report(self):
        r = discover("a", {"a": Record((), True, True, True), "b": Record((), False, True, False)})
        self.assertEqual(r.verdict, "excluded")
        self.assertFalse(r.open_links)

    def test_reject_malformed_evidence(self):
        for row in (Record(complete=1), Record(before="pass"), Record(after=0),
                    Record("bc"), Record((" ",)), None):
            with self.assertRaises((ValueError, TypeError)):
                discover("a", {"a": row})
        with self.assertRaises(ValueError):
            discover("", {})
