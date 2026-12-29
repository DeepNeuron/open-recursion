import json
from pathlib import Path

from research.parallax.math017 import audit


def test_registration():
    assert audit.audit() == json.loads(Path(audit.__file__).with_name('panel.json').read_text())


def test_five_quarters_is_strict():
    # Multiply the four-sign sum by r-1 independent one-bit indicators.
    for r in range(1, 7):
        v = [(4-2*(x & 15).bit_count()) if x < 16 else 0 for x in range(1 << (r+3))]
        assert audit.stats(v) == (r, r+3, 10)


def test_sparse_response_can_have_many_neighbors():
    # Two times minimum support leaves room for a linear form with arbitrarily many inputs.
    for n in (3, 5, 7):
        v = [(n-2*x.bit_count()) if x < 2**n else 0 for x in range(2**(n+3))]
        assert audit.stats(v) == (4, n+3, 2**n)


def test_direct_walsh_signs():
    v = [0, 2, 1, -5, 0, 7, -1, 8]
    direct = [sum(x*(-1)**((s & j).bit_count()) for j, x in enumerate(v)) for s in range(8)]
    assert audit.walsh(v) == direct
