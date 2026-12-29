"""Adversarial controls for PARALLAX private development."""
from itertools import product
import json
from pathlib import Path

import pytest

from research.parallax.private_development import ledger as model


def possibilities(s, w, z=0):
    return {model.ledger(s, x, w, z) for x in product((0, 1), repeat=len(s))}


def test_replay():
    assert model.replay() == json.loads(
        Path(model.__file__).with_name("counts.json").read_text()
    )


def test_opposition_and_tie_are_different():
    assert possibilities([1], 2) == {1, 3}
    assert possibilities([1], 1) == {0, 2}
    assert possibilities([1], 0) == {-1, 1}
    assert model.classify({0, 2}) == "boundary"
    assert model.classify({0}) == "boundary"
    assert model.classify({-2, 0, 2}) == "both"


def test_balancing_at_the_end_does_not_restore_a_missed_deadline():
    assert model.classify(possibilities([1], 2)) == "A"
    assert model.classify(possibilities([1, 0], 2)) == "both"
    # Even with all subsequent order effects removed, a lead persists.
    assert model.classify(possibilities([0] * 3, 0, 3)) == "boundary"
    assert model.classify(possibilities([0] * 4, 0, 3)) == "both"


def test_two_fixed_orders_survive_every_private_prefix():
    for forecasts in product((0, 1), repeat=6):
        private = tuple(1 - b for b in forecasts)
        for n in range(1, 7):
            assert model.ledger([1] * n, private[:n], 2, 0) >= n
            assert model.ledger([0] * n, private[:n], 2, 0) <= -n


def test_off_grid_controls():
    # A strong prior can defeat the chosen order for a short horizon.
    assert model.classify(possibilities([1], 2, -4)) == "B"
    with pytest.raises(ValueError):
        model.ledger([1, 0], [1], 2, 0)
