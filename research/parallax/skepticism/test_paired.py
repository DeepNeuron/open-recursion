"""Same-author adversarial checks. No participant data."""
from fractions import Fraction
from math import comb, factorial, log, sqrt
import unittest

from paired import compare, companion, direction, numerator, UNIT
from design import cutoffs, probability


def binomial_tail(n, w, d, cutoff):
    return Fraction(sum(comb(n, j)*w**j*(d-w)**(n-j)
                        for j in range(cutoff, n+1)), d**n)


class Checks(unittest.TestCase):
    def test_budget(self):
        # Rational lower bound on exp(119²/3200), avoiding a rounded alpha split.
        x = Fraction(119**2, 3200)
        self.assertGreater(sum(x**i/factorial(i) for i in range(13)), Fraction(250, 3))
        self.assertEqual(Fraction(3, 250) + Fraction(1, 2000), Fraction(1, 80))
        radius = sqrt(2*log(80)/1600)
        for m in (-1, 0, 1):
            for delta in range(-1600, 1601):
                self.assertEqual(delta/1600-radius > m/20, delta >= 80*m+119)

    def test_zero_loss_thresholds(self):
        self.assertEqual(cutoffs(0), (199, 111, 120))
        for k, boundary in zip(("original", "mixture_only", "proposed"), cutoffs(0)):
            self.assertFalse(direction(boundary-1, 0)[k])
            self.assertTrue(direction(boundary, 0)[k])

    def test_alternate_rational_calculation(self):
        for w, l in [(0, 0), (120, 0), (800, 640), (899, 700), (0, 1600)]:
            for m in (-1, 0, 1):
                def factor(x, j):
                    return 1 + (x - Fraction(m, 20))/j
                result = sum(factor(1, j)**w * factor(-1, j)**l * factor(0, j)**(1600-w-l)
                             for j in (2, 4, 8, 16))
                self.assertEqual(result, Fraction(numerator(w, l, m), UNIT))

    def test_equal_net_opposite_decisions(self):
        quiet, churn = compare(160, 0), compare(800, 640)
        self.assertEqual(quiet["change_pp"], churn["change_pp"])
        self.assertEqual((quiet["outcome"], churn["outcome"]), ("above", "inconclusive"))

    def test_loss_of_standalone(self):
        result = direction(899, 700)
        self.assertTrue(result["original"] and result["proposed"])
        self.assertFalse(result["mixture_only"])

    def test_reverse_and_ties(self):
        self.assertEqual(compare(0, 0)["outcome"], "below")
        self.assertEqual(compare(0, 0, 0)["outcome"], "inconclusive")
        self.assertEqual(compare(80, 0)["outcome"], "inconclusive")
        self.assertTrue(direction(0, 0, -1)["extra"])
        for w, l in [(400, 300), (1600, 0), (0, 1100), (0, 100)]:
            self.assertEqual(compare(w, l, 0)["above"], compare(l, w, 0)["below"])

    def test_ignore_margin(self):
        # All discordances positive at the +5 pp null. A zero-null signed
        # comparison would pass with seven such outcomes almost surely.
        self.assertLess(Fraction(1, 2**7), Fraction(1, 80))
        self.assertGreater(binomial_tail(1600, 1, 20, 7), Fraction(999, 1000))
        self.assertFalse(direction(7, 0)["proposed"])

    def test_shared_shock(self):
        # All 1,600 outcomes copy one Bernoulli(.05) draw. Null holds,
        # independence fails. This law makes both tests trigger with p=.05.
        for key in ("original", "proposed"):
            self.assertTrue(direction(1600, 0)[key])
            self.assertFalse(direction(0, 0)[key])
        self.assertGreater(Fraction(1, 20), Fraction(1, 80))

    def test_exact_planning(self):
        for rule, threshold in zip(("original", "mixture_only", "proposed"), (199, 111, 120)):
            expected = float(binomial_tail(1600, 1, 10, threshold))
            self.assertAlmostEqual(probability(.10, 0)[rule], expected, delta=2e-11)

    def test_invalid(self):
        for w, l in [(-1, 0), (1, 1600), (1, True), (1.0, 1)]:
            with self.assertRaises(ValueError):
                compare(w, l)
        with self.assertRaises(ValueError):
            compare(10, 0, -1)

    def test_companion(self):
        rows = [dict(id=str(i), arm=a, success=a == "D" and i < 120, adverse=False,
                     state="adjudicated") for i in range(1600) for a in "ABCD"]
        result = companion(rows)
        self.assertFalse(result["release_authorized"])
        self.assertEqual(result["contrasts"]["DB"]["outcome"], "above")
        self.assertEqual(result["contrasts"]["DC"]["margin_pp"], 0)
        for invalid in [rows[1:], rows[1:]+[rows[1]], rows[:-1]+[dict(rows[-1], state="timeout")]]:
            with self.assertRaises(ValueError):
                companion(invalid)


if __name__ == "__main__":
    unittest.main()
