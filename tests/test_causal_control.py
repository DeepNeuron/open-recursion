"""Adversarial controls for decisive actions and robust outcome choice."""
from fractions import Fraction
from itertools import product
import json
from pathlib import Path

from research.parallax.causal_control import oracle as o


def test_registered_grid():
    counts = o.replay()
    assert counts == json.loads(Path(o.__file__).with_name("counts.json").read_text())
    assert sum(row["total"] for row in counts["tables"].values()) == 65814
    assert all(row["decisive"] == 2 for row in counts["tables"].values())
    assert sum(counts["policies"].values()) == 21840


def test_one_context_is_not_every_context():
    # AND is sensitive to each coordinate somewhere, but has a flat edge.
    assert not o.decisive([0, 0, 0, 1], 2)
    assert o.decisive([1, 0, 0, 1], 2)
    assert not o.decisive([0, 0], 1)


def test_unknown_orientation_and_last_move_repair():
    for n in range(7):
        words = list(product((0, 1), repeat=n))
        for sig in product((0, 1), repeat=2):
            outcomes = {o.pair(sig, p) for p in product(words, repeat=2)}
            for target in (0, 1):
                assert ((target, target) in outcomes) == (n > 0 and sig[0] != sig[1])
        for moves in words:
            for target in (0, 1):
                # Each fixed plan wins exactly once over the fair hidden bit.
                assert sum(o.play(w, moves) == target for w in (0, 1)) == 1
                for w in (0, 1):
                    repair = int(o.play(w, moves) != target)
                    assert o.play(w, moves + (repair,)) == target


def test_fair_hidden_bit_and_biased_prior():
    # Unequal coin weights independent of the world.
    plans = [((0,), Fraction(1, 5)), ((1,), Fraction(4, 5))]
    def success(p):
        return sum(q * r for w, q in [(0, 1-p), (1, p)] for plan, r in plans
                   if o.play(w, plan) == 0)
    assert success(Fraction(1, 2)) == Fraction(1, 2)
    assert success(Fraction(3, 4)) != Fraction(1, 2)


def test_every_later_finite_readout_changes():
    for n in range(1, 9):
        for x in product((0, 1), repeat=n):
            for i in range(n):
                y = x[:i] + (1 - x[i],) + x[i+1:]
                for m in range(i + 1, n + 1):
                    delta = abs(sum(x[:m]) - sum(y[:m]))
                    assert Fraction(delta, (m+1)**2) == Fraction(1, (m+1)**2)
                    assert sum(x[:m]) * m < (m+1)**2
    # Normalizing by n instead permits limits 0 and 1.
    assert {Fraction(sum([b] * 7), 7) for b in (0, 1)} == {0, 1}
