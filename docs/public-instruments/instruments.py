"""Human-operated reference utilities; no inference, training or actuation.
Provenance: ChatGPT GPT-6.2, requested by Deep Prasad, 2026-12-11.
Public reference implementation, not the private experimental harness.
"""
from dataclasses import dataclass
from enum import Enum
from fractions import Fraction

class Kind(str, Enum):
    HYPOTHESIS = "hypothesis"
    OBSERVATION = "observation"
    REPORT = "report"
    PREDICTION = "prediction"

@dataclass(frozen=True)
class Record:
    identifier: str
    kind: Kind
    source: str
    value: Fraction | int | None = None

def evaluate_polynomial(coefficients, x):
    """Exact rational evaluation; coefficients ordered constant first."""
    result = Fraction(0)
    x = Fraction(x)
    for coefficient in reversed(tuple(coefficients)):
        result = result*x + Fraction(coefficient)
    return result

def reference_review(records, identifier, expected_kind):
    """Check identity/type only. Never certify truth or source trust."""
    if not isinstance(identifier, str) or not identifier.strip():
        return "unresolved"
    matches = [r for r in records if r.identifier == identifier]
    if len(matches) != 1:
        return "unresolved"
    try:
        actual = Kind(matches[0].kind)
        expected = Kind(expected_kind)
    except ValueError:
        return "unresolved"
    return "type_match" if actual == expected else "type_mismatch"

def compare_values(left, right):
    """Compare values without merging identities or elevating source standing."""
    # bool is an int subclass, so check for plain integers explicitly.
    if not all(type(value) is int or isinstance(value, Fraction)
               for value in (left.value, right.value)):
        return "unresolved"
    return "equal" if left.value == right.value else "different"

if __name__ == "__main__":
    prediction = Record("p1", Kind.PREDICTION, "exact polynomial evaluation",
                        evaluate_polynomial([1, 2], 3))
    report = Record("r1", Kind.REPORT, "illustrative unverified source", Fraction(7))
    print("Value comparison:", compare_values(prediction, report))
    print("Report as observation:", reference_review([prediction, report], "r1", Kind.OBSERVATION))
