"""Separate exact checks by latent worlds, policy strings and cap mixtures."""
from fractions import Fraction as F
from itertools import product
import unittest

from hope import PRIOR, SENSE, TARGET, after_miss, optimal, reserve, score


def worlds(n, s, real):
    # Enumerate every full observation stream, even after a hit.
    hit = cost = reward = F(0)
    for bits in product((0, 1), repeat=n):
        ones = sum(bits)
        w = s**ones * (1-s)**(n-ones)
        if ones:
            hit += w
            cost += w*(bits.index(1)+1+4)
            reward += w*24*real
        else:
            cost += w*n
    return hit, cost, reward-cost


def bellman(n, p, s):
    """Recurse through both outcomes. No one-step stopping shortcut."""
    if not n:
        return F(0)
    hit = p*s
    future = 0 if hit == 1 else bellman(n-1, (p-hit)/(1-hit), s)
    return max(0, -1 + hit*20 + (1-hit)*future)


def crossings(points, axis, level):
    """Extreme feasible mixtures from arbitrary pairs, not just neighbors."""
    for x in points:
        if x[axis] >= level:
            yield x
        for y in points:
            if x[axis] < level < y[axis]:
                w = (level-x[axis])/(y[axis]-x[axis])
                yield tuple((1-w)*a+w*b for a, b in zip(x, y))


class Attack(unittest.TestCase):
    def test_grid(self):
        for s in (F(1, 4), SENSE, F(3, 4), F(1)):
            for i in range(101):
                p = F(i, 100)
                vals = []
                for n in range(13):
                    vals.append(score(n, p, s).net)
                    self.assertEqual(vals.index(max(vals)), optimal(n+4, p, s))
                    self.assertEqual(max(vals), bellman(n, p, s))

    def test_worlds(self):
        for n, s, false in product(range(9), (F(1, 4), SENSE, F(3, 4), F(1)), (F(0), F(1, 20))):
            hit, rc, rv = worlds(n, s, True)
            _, ac, av = worlds(n, false, False)
            self.assertEqual(score(n, false=false, s=s),
                             (hit, hit/5, (rc+4*ac)/5, (rv+4*av)/5))

    def test_policy_strings(self):
        # One deterministic choice after each possible prefix of misses.
        # A refusal terminates search even if later unreachable bits say act.
        values = []
        for policy in product((False, True), repeat=8):
            total = F(0)
            for actual in (False, True):
                live = F(1 if actual else 4, 5)
                for go in policy:
                    if not go:
                        break
                    total -= live
                    if actual:
                        live /= 2
                        total += 20*live
            cap = policy.index(False) if False in policy else 8
            self.assertEqual(total, score(cap).net)
            values.append(total)
        self.assertEqual(max(values), F(11, 10))

    def test_frontier(self):
        pts = [(score(n).coverage, score(n).net) for n in range(13)]
        self.assertEqual(max(v for q, v in crossings(pts, 0, TARGET)), -F(1, 10))
        self.assertEqual(max(q for q, v in crossings(pts, 1, 0)), F(52, 55))
        for n, (q, v) in enumerate(pts):
            self.assertLessEqual(v + 22*q, F(104, 5))
            self.assertEqual(v + 22*q == F(104, 5), n in (4, 5))
        self.assertEqual(score(5).net, -F(41, 80))
        self.assertEqual(score(5).success, F(31, 160))

    def test_thresholds(self):
        for s in (F(1, 4), SENSE, F(3, 4), F(1)):
            for target in (SENSE, F(3, 4), TARGET, F(1)):
                b = reserve(target, s)
                if b is None:
                    self.assertTrue(target == 1 and s < 1)
                else:
                    self.assertLess(score(b-5, s=s).coverage, target)
                    self.assertGreaterEqual(score(b-4, s=s).coverage, target)
        self.assertEqual([reserve(x) for x in (0, SENSE, F(3, 4), TARGET, 1)],
                         [0, 5, 6, 9, None])
        self.assertEqual([optimal(b) for b in range(10)], [0]*5+[1]+[2]*4)
        self.assertEqual(after_miss(PRIOR), F(1, 9))
        self.assertEqual(after_miss(F(1, 9)), F(1, 17))
        self.assertEqual(optimal(9, F(1, 10)), 0)
        self.assertEqual(score(1, F(1, 10)).net, 0)

    def test_dependence(self):
        streams = [list(product((0, 1), repeat=2)), [(0, 0), (1, 1)], [(0, 1), (1, 0)]]
        for pairs, expected in zip(streams, (F(3, 4), F(1, 2), F(1))):
            for col in zip(*pairs):
                self.assertEqual(F(sum(col), len(col)), SENSE)
            self.assertEqual(F(sum(map(any, pairs)), len(pairs)), expected)

    def test_false_alarms_and_budget(self):
        values = [score(n, false=F(1, 20)).net for n in range(13)]
        self.assertEqual(values[1:3], [F(21, 25), F(207, 250)])
        self.assertEqual(values.index(max(values)), 1)
        # A signal could still be observed with four units but never exercised.
        self.assertEqual(optimal(4, 1, 1), 0)
        self.assertEqual(optimal(5, 1, 1), 1)
        self.assertIsNone(reserve(TARGET, 0))

    def test_same_actions_different_reasons(self):
        # With budget nine, all three take five probes on the miss path.
        mandated = reserve(TARGET)-4
        informed = optimal(9, F(7, 10))
        frozen = sum(PRIOR*SENSE*20 > 1 for _ in range(9-4))
        self.assertEqual((mandated, informed, frozen), (5, 5, 5))
        # Grant more funds and remove the coverage mandate. Separate the
        # three under the stated response assumptions, without diagnosing anyone.
        self.assertEqual((optimal(10), optimal(10, F(7, 10)), 10-4), (2, 5, 6))

    def test_input(self):
        for args in [(-1,), (True,), (5, .2), (5, 2), (5, 1, -1)]:
            with self.assertRaises(ValueError):
                optimal(*args)
        with self.assertRaises(ValueError):
            after_miss(1, 1)


if __name__ == "__main__":
    unittest.main()
