from fractions import Fraction as F
import json
from pathlib import Path

import pytest

from research.parallax.math007 import audit, synthesis as s


def test_registered_replay():
    assert audit.run() == json.loads(Path(audit.__file__).with_name("panel.json").read_text())


def test_distinct_attack_modes():
    f = (1, -1, -1, 1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1, -1)
    spec = s.Spectrum(f)
    assert audit.hard(f, spec) == (3, 12, F(7, 8), 1)
    for L, expected, truth in [(2, F(94681, 170170), F(39, 70)),
                                (9, F(3031383, 3617600), F(160551, 191425))]:
        model = s.Filter(spec, L)
        last = model.search()[-1]
        assert model.score(last) == expected < truth
        assert max(map(model.score, s.adjacent(last))) <= expected
        assert model.score(model.best(s.allocations(4))) == truth


def test_corrupt_residual_rejected(monkeypatch):
    f = (-1, -1, -1, -1, -1, -1, 1, 1)
    model = s.Filter(s.Spectrum(f), 2)
    path = model.search()
    assert model.score(path[-1]) == F(5, 12)
    monkeypatch.setattr(model, "residual", lambda p: f)
    with pytest.raises(ArithmeticError, match="resolvent"):
        audit.check_filter(f, model, path, F(5, 12), F(1, 2))


def test_exact_one_mode_and_invalid_budgets():
    spec = s.Spectrum((1, -1, -1, 1))
    model = s.Filter(spec, 1)
    assert model.score((6, 6)) == model.score((0, 12)) == F(1, 2)
    with pytest.raises(ValueError):
        s.Filter(spec, 0)
    with pytest.raises(ValueError):
        spec.cover(3)


def test_exploratory_exhaustion_and_witnesses():
    from research.parallax.math007 import attack
    report = json.loads(Path(attack.__file__).with_name("attack.json").read_text())
    assert attack.run() == report
    for panel in report.values():
        assert panel["counts"]["two_step_traps"] == 0
        for label, w in panel["witnesses"].items():
            table = tuple(-1 if w["negative_bits"] >> x & 1 else 1 for x in range(16))
            model = s.Filter(s.Spectrum(table), F(w["budget"]))
            here, there = tuple(w["local"]), tuple(w["best"])
            assert model.score(here) == F(w["local_units"], w["divisor"])
            assert model.score(there) == F(w["best_units"], w["divisor"])
            assert model.score(there) == max(map(model.score, s.allocations(4)))
            assert max(map(model.score, s.adjacent(here))) <= model.score(here)
            if label == "strict":
                assert max(map(model.score, s.adjacent(here))) < model.score(here)
