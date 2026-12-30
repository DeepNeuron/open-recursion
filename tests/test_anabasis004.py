"""Independent checks on the arithmetic and the scope of PRE-9320."""
from fractions import Fraction
from itertools import product
import json

import pytest

from research.anabasis004 import audit, discovery as s, experiment as ex


def load(name):
    return json.loads((ex.HERE / name).read_bytes())


def test_frozen_holdout_and_independent_rational_rounding():
    raw = (ex.HERE / "forecast.json").read_bytes()
    actual = load("observed.json")
    assert audit.score(raw, actual) == load("report.json")
    assert load("report.json")["totals"] == dict(joint=0, half_up=80, integer_reference=0)
    for e in ex.EXPONENTS:
        for (n, d), digit in zip(ex.FRESH, actual[str(e)], strict=True):
            assert int(digit) == round(Fraction(4*n + d, 4)) - n


def test_both_full_grammars_and_same_public_probe():
    assert set(s.models_a([])) == s.models_b([]) == set(product((0, 1), repeat=8))
    f = load("forecast.json")
    a, b = f["seed"]["a"], f["seed"]["b"]
    before = s.compatible(s.models_a(a), s.models_b(b))
    assert len(before) == 2 and s.DEFAULT in before
    left, right = s.models_a(a+[f["probe"]]), s.models_b(b+[f["probe"]])
    assert (len(left), len(right)) == (16, 8)
    assert s.compatible(left, right) == {tuple(f["model"]["table"])}
    # Each incomplete record admits at least one explicit nonsymmetric model.
    for versions in (before, left, right):
        assert any(not s.laws(t) for t in versions)
    assert s.laws(tuple(f["model"]["table"])) == {0}


def test_experiment_is_optimal_and_nonseparating_queries_fail():
    f = load("forecast.json")
    m = f["model"]
    assert f["probe"] == [2, 2, 0]
    assert [r[:2] for r in m["splits"] if min(r[2:])] == [[2, 2], [4, 2]]
    assert all(sum(r[2:]) == 2 for r in m["splits"])
    with pytest.raises(ValueError):
        s.learn(f["seed"]["a"], f["seed"]["b"], [2, 1, 0])
    with pytest.raises(ValueError):
        s.compatible(s.models_a([(2, 2, 0)]), s.models_b([(2, 2, 1)]))


def test_one_shared_lie_restores_unanimous_half_up():
    f = load("forecast.json")
    wrong = s.compatible(s.models_a(f["seed"]["a"] + [[2, 2, 1]]),
                         s.models_b(f["seed"]["b"] + [[2, 2, 1]]))
    assert wrong == {s.DEFAULT} and s.laws(s.DEFAULT) == set()


def test_finite_transcript_cannot_establish_periodicity():
    # This possible world changes just one unseen answer. No hardware claim.
    def rival(n, d):
        return audit.nearest(n, d) ^ int((n, d) == (38, 2))
    cases = ex.A + ex.B + ((2, 2),) + ex.FRESH
    assert all(rival(n, d) == audit.nearest(n, d) for n, d in cases)
    assert rival(38, 2) != audit.nearest(38, 2)
    assert rival(38, 2) != rival(36, 2)


def test_tampering_truncation_and_wrong_outcomes():
    raw = (ex.HERE / "forecast.json").read_bytes()
    actual = load("observed.json")
    with pytest.raises(ValueError):
        audit.score(raw + b" ", actual)
    with pytest.raises(ValueError):
        audit.score(raw, {**actual, "0": actual["0"][:-1]})
    changed = {**actual, "0": "1" + actual["0"][1:]}
    assert audit.score(raw, changed)["totals"]["joint"] == 1


def test_equal_propositions_have_different_proof_dependencies():
    from hashlib import sha256
    projection = load("projection.json")
    assert projection["source_sha256"] == sha256((ex.HERE / "Reflection.lean").read_bytes()).hexdigest()
    assert projection["comparisons"] == 1
    assert projection["slots"] == {"viaData": [1, 2, 3, 4], "viaSpec": [5]}
