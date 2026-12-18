"""Public interface checks; not private model evaluation.
Provenance: ChatGPT GPT-6.2, requested by Deep Prasad, 2026-12-11.
"""
import unittest
from fractions import Fraction
from instruments import Kind, Record, evaluate_polynomial, reference_review, compare_values

class InstrumentsTests(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(evaluate_polynomial([1, 2, 3], Fraction(1, 2)), Fraction(11, 4))

    def test_identity(self):
        p = Record("p", Kind.PREDICTION, "calculation", Fraction(7))
        r = Record("r", Kind.REPORT, "unverified", Fraction(7))
        self.assertEqual(compare_values(p, r), "equal")
        self.assertEqual(reference_review([p,r], "r", Kind.OBSERVATION), "type_mismatch")
        self.assertEqual(reference_review([p,r], "missing", Kind.REPORT), "unresolved")
        self.assertEqual(reference_review([r,r], "r", Kind.REPORT), "unresolved")
        self.assertEqual(reference_review([p,r], "p", Kind.PREDICTION), "type_match")

    def test_unknown(self):
        a = Record("a", Kind.REPORT, "unknown")
        self.assertEqual(compare_values(a,a), "unresolved")

if __name__ == "__main__":
    unittest.main()
