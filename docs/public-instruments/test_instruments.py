"""Public interface checks; not private model evaluation.
Provenance: ChatGPT GPT-6.2, requested by Deep Prasad, 2026-12-11.
"""
import unittest
from decimal import Decimal
from fractions import Fraction
from instruments import Kind, Record, evaluate_polynomial, reference_review, compare_values

class InstrumentsTests(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(evaluate_polynomial([1, 2, 3], Fraction(1, 2)), Fraction(11, 4))

    def test_polynomial_requires_exact_inputs_before_conversion(self):
        for value in (True, False, 0.1, Decimal("0.1"), "1/10", None):
            with self.subTest(position="x", value=value):
                with self.assertRaisesRegex(TypeError, "x must"):
                    evaluate_polynomial([0, 1], value)
            with self.subTest(position="coefficient", value=value):
                with self.assertRaisesRegex(TypeError, "coefficient 1"):
                    evaluate_polynomial([1, value], 2)

    def test_polynomial_rejects_ambiguous_coefficient_containers(self):
        for values in ("12", b"12", bytearray(b"12"), memoryview(b"12"),
                       {0: 1, 1: 2}, {1, 2}, frozenset({1, 2})):
            with self.subTest(values=values):
                with self.assertRaisesRegex(TypeError, "ordered"):
                    evaluate_polynomial(values, 3)

    def test_polynomial_preserves_order_and_exact_results(self):
        coefficients = iter([Fraction(1, 3), -2, 5])
        self.assertEqual(evaluate_polynomial(coefficients, Fraction(-1, 2)), Fraction(31, 12))
        self.assertEqual(evaluate_polynomial([0, 10], Fraction(1, 10)), 1)
        self.assertEqual(evaluate_polynomial([], 42), Fraction(0))
        self.assertIsInstance(evaluate_polynomial([1, 2], 3), Fraction)

    def test_identity(self):
        p = Record("p", Kind.PREDICTION, "calculation", Fraction(7))
        r = Record("r", Kind.REPORT, "unverified", Fraction(7))
        self.assertEqual(compare_values(p, r), "equal")
        self.assertEqual(reference_review([p,r], "r", Kind.OBSERVATION), "type_mismatch")
        self.assertEqual(reference_review([p,r], "missing", Kind.REPORT), "unresolved")
        self.assertEqual(reference_review([r,r], "r", Kind.REPORT), "unresolved")
        self.assertEqual(reference_review([p,r], "p", Kind.PREDICTION), "type_match")

    def test_reference_requires_a_nonblank_identifier(self):
        for identifier in ("", " \t\n", None, 0):
            with self.subTest(identifier=identifier):
                r = Record(identifier, Kind.REPORT, "example")
                self.assertEqual(reference_review([r], identifier, Kind.REPORT), "unresolved")

    def test_reference_requires_known_kinds(self):
        for actual, expected in [("reprot", "reprot"), (None, None),
                                 ("reprot", Kind.REPORT), (Kind.REPORT, "reprot")]:
            with self.subTest(actual=actual, expected=expected):
                r = Record("r", actual, "example")
                self.assertEqual(reference_review([r], "r", expected), "unresolved")

    def test_reference_preserves_exact_ids_and_serialized_kinds(self):
        r = Record("r", "report", "example")
        self.assertEqual(reference_review([r], "r", Kind.REPORT), "type_match")
        self.assertEqual(reference_review([r], "r", "observation"), "type_mismatch")
        self.assertEqual(reference_review([r], " r ", "report"), "unresolved")

    def test_compare_requires_exact_values_on_both_sides(self):
        for value, other in [(True, Fraction(1)), (False, 0), ("missing", "missing"),
                             ([], []), (0.1, Fraction(1, 10)), (None, Fraction(1))]:
            with self.subTest(value=value):
                a = Record("a", Kind.REPORT, "example", value)
                b = Record("b", Kind.PREDICTION, "example", other)
                self.assertEqual(compare_values(a, b), "unresolved")
                self.assertEqual(compare_values(b, a), "unresolved")

    def test_compare_preserves_exact_integer_and_fraction_values(self):
        n = 2**80
        a = Record("a", Kind.REPORT, "example", n)
        b = Record("b", Kind.PREDICTION, "example", Fraction(2*n, 2))
        c = Record("c", Kind.OBSERVATION, "example", Fraction(2*n + 1, 2))
        self.assertEqual(compare_values(a, b), "equal")
        self.assertEqual(compare_values(a, c), "different")
        self.assertEqual(compare_values(c, b), "different")

    def test_unknown(self):
        a = Record("a", Kind.REPORT, "unknown")
        self.assertEqual(compare_values(a,a), "unresolved")

if __name__ == "__main__":
    unittest.main()
