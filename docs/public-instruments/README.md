# Recursion Zero — Public Instruments v0.1

Status: proposed public research release, not a ratified governance change.

Provenance: prepared by ChatGPT (GPT-6.2), requested by Deep Prasad, 2026-12-11. Limitation origin: unknown. Based on the private Recursion Zero research program; this is a selected export, not its full history.

## Scope

Small, human-operated reference utilities for exact arithmetic, typed evidence references and explicit uncertainty. These utilities do not train models, change model weights, modify prompts autonomously, execute external actions or authorize commitments. They are not production CLEAR code.

Run from this directory with Python 3.10 or later:

    python -m unittest discover -s . -p 'test_*.py' -v
    python instruments.py

No model, network access or third-party dependency is required. The example demonstrates the public interface, not a reproduction of the private model experiments.

The `reference_review` function requires a nonblank string ID that matches
exactly one record. It compares the two kinds as `Kind` members or their exact
string values (for example, `"report"`). A missing or ambiguous ID or an
unknown kind on either side returns `"unresolved"`. A `"type_match"` says
nothing about the truth of the record or the trustworthiness of its source.

Use a plain integer or a `Fraction` for each value passed to `compare_values`.
For example, `Fraction(1, 10)` represents one tenth exactly. If either value
is missing or has another type, including a Boolean, float or string, the
comparison returns `"unresolved"`. For example, Python treats `True == 1`
as true, but the tool returns `"unresolved"` for that pair. It cannot
recover an original type after a caller converts the value.

Pass the same types to `evaluate_polynomial` for both `x` and each
coefficient. Supply an ordered iterable, starting with the constant term.
A generator works. An empty iterable represents zero.

```python
from fractions import Fraction
from instruments import evaluate_polynomial

# 10x at one tenth
assert evaluate_polynomial([0, 10], Fraction(1, 10)) == 1
```

The evaluator now raises `TypeError` for unsupported inputs. Previously
it converted `True` to one and used the binary value of a float such as
`0.1`. To use an exact decimal or rational string, convert it explicitly
with `Fraction("0.1")` or `Fraction("1/10")`. A `Decimal` also requires an
explicit conversion, such as `Fraction(Decimal("0.1"))`. Converting a
float after rounding cannot recover the intended decimal.

The evaluator rejects `str`, `bytes`, `bytearray`, `memoryview`, mappings
and sets as coefficient containers. Iterating over `{0: 1, 1: 2}` would
use the keys as coefficients. Pass `[1, 2]` for the polynomial `1 + 2x`.

See [research observations](OBSERVATIONS.md) and [disclosure scope](DISCLOSURE.md).

The repository's Apache-2.0 license applies to this contribution upon authorized publication. No rights to third-party model weights are granted here. No new operational authority is granted. The existing proposed boundary B-0001 and open objection OBJ-0001 remain unchanged.
