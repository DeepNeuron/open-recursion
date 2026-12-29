import json
from pathlib import Path

from research.parallax.math015 import audit


def test_panel():
    saved = Path(audit.__file__).with_name("panel.json")
    assert audit.audit() == json.loads(saved.read_text())


def test_monomials():
    for mask in range(1, 16):
        f = [(-1)**((x & mask).bit_count()) for x in range(16)]
        assert audit.verify(f) == mask.bit_count()


def test_non_boolean_scaling_identity():
    values = [0, 2, -5, 4, 1, 7, 0, 1]
    assert audit.walsh(audit.walsh(values)) == [8*x for x in values]
