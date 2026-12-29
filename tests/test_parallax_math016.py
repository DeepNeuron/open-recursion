import json
from pathlib import Path

from research.parallax.math016 import audit


def test_panel():
    saved = Path(audit.__file__).with_name("panel.json")
    assert audit.audit() == json.loads(saved.read_text())


def test_equal_energy_opposite_localization():
    assert audit.verify(3, 0) == "1/32"
    assert audit.verify(3, 7) == "1/2"


def test_block_order():
    for s in (1, 2, 4):
        assert audit.verify(3, s) == "25/288"
