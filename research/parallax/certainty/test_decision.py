"""Same-author adversarial replay via fully specified, state-conditioned trees."""
from fractions import Fraction as F
from itertools import product
import unittest

from decision import band, best, reveal, solve

LEAVES = ("left", "right", "decline")


def policies(n):
    if not n:
        return LEAVES
    return LEAVES + tuple(product(policies(n-1), repeat=2))


def oracle(tree, state):
    if tree in LEAVES:
        return 0 if tree == "decline" else (1 if tree == state else -4)
    high, low = tree if state == "left" else reversed(tree)
    # Original probabilities of seeing each signal and surviving are .60 and .20.
    return (3*oracle(high, state) + oracle(low, state))*F(1, 5) - F(1, 20)


class Replay(unittest.TestCase):
    def test_exhaustive(self):
        for n, size in enumerate((3, 12, 147)):
            table = [(t if t in LEAVES else "probe", oracle(t, "left"), oracle(t, "right"))
                     for t in policies(n)]
            self.assertEqual(len(table), size)
            for i in range(50, 101):
                p = F(i, 100)
                result = solve(p, n)
                scores = {}
                for action, a, b in table:
                    val = p*a + (1-p)*b
                    scores[action] = max(scores.get(action, val), val)
                self.assertEqual(result, scores, (n, i))

    def test_fixed_cohort(self):
        for k in range(13):
            v = reveal(k)
            self.assertEqual(v["timely"] + v["wrong"] + v["expired"], 1)
            if k:
                self.assertGreater(v["accuracy"], reveal(k-1)["accuracy"])
                self.assertLess(v["timely"], reveal(k-1)["timely"])
            self.assertEqual(reveal(k, 0)["timely"], v["accuracy"])

    def test_distinct_crossings(self):
        self.assertEqual(reveal(1, F(1, 17))["timely"], reveal(0)["timely"])
        v = reveal(1, F(3, 23))
        self.assertEqual(v["wrong"], v["expired"])
        self.assertGreater(reveal(1)["wrong"], reveal(1)["expired"])
        self.assertLess(reveal(2)["wrong"], reveal(2)["expired"])

    def test_band(self):
        self.assertEqual(band(F(1, 5)), (F(17, 28), F(7, 8)))
        for j in range(101):
            h = F(j, 100)
            edges = band(h)
            if edges is not None:
                lo, hi = edges
                self.assertEqual(best(solve(lo, hazard=h)), {"decline", "probe"})
                self.assertEqual(best(solve(hi, hazard=h)), {"left", "probe"})
            for i in range(50, 101):
                p = F(i, 100)
                self.assertEqual(best(solve(p, hazard=h)) == {"probe"},
                                 bool(edges and lo < p < hi))

    def test_collapse_and_myopia(self):
        self.assertIsNone(band(F(7, 8)))
        self.assertEqual(best(solve(F(4, 5), hazard=F(7, 8))), {"left", "decline", "probe"})
        self.assertEqual(solve(F(1, 2), 1)["probe"], -F(1, 20))
        self.assertEqual(solve(F(1, 2), 2)["probe"], F(11, 100))
        self.assertEqual(best(solve(F(17, 20), hazard=F(5, 13))), {"left", "probe"})

    def test_controls(self):
        for i in range(50, 101):
            p = F(i, 100)
            stop = max(solve(p, 0).values())
            self.assertGreaterEqual(solve(p, 1, 0, 0)["probe"], stop)
            self.assertEqual(solve(p, 1, 0, 0, 1)["probe"], 1)
            self.assertEqual(solve(p, 2, 0, 0, F(1, 2))["probe"], stop)
            self.assertEqual(solve(p, 2, 1)["probe"], -F(1, 20))
        # Each possible signal changes the posterior, neither changes the act.
        self.assertEqual(solve(F(19, 20), 1, 0, 0)["probe"], F(3, 4))

    def test_reject(self):
        for args in [(0.7,), (F(6, 5),), (1, -1), (1, 1, 0, -1), (1, 1, 0, 0, 2)]:
            with self.assertRaises(ValueError):
                solve(*args)


if __name__ == "__main__":
    unittest.main()
