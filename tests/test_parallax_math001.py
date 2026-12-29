"""Quick independent checks. Run the full precommitted panel separately."""
import hashlib
from pathlib import Path

import pytest
import yaml

from research.parallax.math001 import butterfly, challenge


def test_frozen_walk():
    src = Path(butterfly.__file__)
    pre = yaml.safe_load((src.parents[3] / 'prereg' / 'PRE-3101.yaml').read_text())
    assert hashlib.sha256(src.read_bytes()).hexdigest() in pre["design"]


def test_oracle_rejects_each_independent_fault():
    challenge.controls()


@pytest.mark.parametrize("n", [0, 1, 2])
def test_all_small_butterflies(n):
    for wings in butterfly.examples(n, 1 << n):
        result, _ = butterfly.construct(n, wings, audit=True)
        assert not challenge.errors(n, wings, result)


def test_offering_single_flips_is_not_enough():
    # 00 can flip either bit in isolation, but 11 is missing.
    w = {0: 3, 1: 0, 2: 0}
    with pytest.raises(ValueError):
        butterfly.construct(2, w)
    assert not challenge.solutions(2, w)


def test_stack_and_collisions():
    w = {0: 0, 1: 2, 3: 4, 7: 0}
    moves = []
    result, count = butterfly.construct(3, w, audit=True, trace=lambda k, d: moves.append(k))
    assert count == 333
    assert {"repair", "toggle", "push", "pop", "enter", "leave", "collision", "wing"} <= set(moves)
    assert not challenge.errors(3, w, result)
    assert tuple(result[x] for x in w) in challenge.solutions(3, w)
