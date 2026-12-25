import copy
from fractions import Fraction

import pytest

from calibration.runiversic.zeno import instrument as r


@pytest.fixture
def protocol():
    return r.load_protocol((r.FIXTURES / "protocol.json").read_bytes(),
                           (r.FIXTURES / "protocol.sha256").read_text().strip())


@pytest.fixture
def result():
    return r.verify()


def test_frozen_result(result):
    assert len(result["cases"]) == 19
    assert len(result["pairs"]) == 11
    assert sum(bool(p["position_witnesses"]) for p in result["pairs"]) == 8
    assert sum(bool(p["rich_witnesses"]) for p in result["pairs"]) == 4
    assert result["phenomenological_identity"] == "unidentified"


def test_dichotomy_exact(result):
    for step in result["dichotomy"]:
        n = step["n"]
        partial, residual = Fraction(*step["partial_sum"]), Fraction(*step["residual"])
        assert residual == Fraction(1, 2**n) and residual > 0
        assert partial + residual == 1
    assert result["dichotomy"][-1]["residual"] == [1, 256]
    assert result["continuous_model_limit"] == [1, 1]


def test_arrow_position_is_not_derivative(result):
    pair = next(p for p in result["pairs"] if p["group"] == "arrow")
    assert pair["position_witnesses"] == ["relative_polynomial"]
    assert pair["rich_witnesses"] == []
    cs = {c["id"]: c["observations"] for c in result["cases"]}
    assert cs["arrow-rest"]["relative_position"] == cs["arrow-excursion"]["relative_position"]
    assert cs["arrow-excursion"]["relative_derivative"]["payload"] == [[1, 1], [-1, 1]]
    assert r.at([0, 1, -1], Fraction(1, 2)) == Fraction(1, 4)


def test_refinement_and_finite_jet(result):
    pairs = {(p["left"], p["right"]): p for p in result["pairs"]}
    assert not pairs["refined-rest", "refined-excursion"]["position_key_equal"]
    assert pairs["refined-rest", "refined-hidden"]["position_witnesses"] == ["relative_polynomial"]
    assert pairs["jet-rest", "jet-excursion"]["rich_witnesses"] == ["relative_polynomial"]
    assert r.at([0, 0, 1, -2, 1], Fraction(1, 2)) == Fraction(1, 16)
    assert r.at([0, 1, -3, 2], Fraction(1, 4)) != 0


def test_common_motion_with_and_without_external_anchor(result):
    pairs = {p["group"]: p for p in result["pairs"] if p["group"] != "refined"}
    assert pairs["common-motion"]["position_witnesses"] == ["observer_polynomial"]
    assert not pairs["common-motion"]["rich_key_equal"]
    assert pairs["anchor-masked"]["rich_witnesses"] == ["observer_polynomial"]
    cs = {c["id"]: c["observations"] for c in result["cases"]}
    assert cs["anchor-moving"]["external_anchor"] == {"access": "withheld", "payload": None}
    assert cs["common-moving"]["relative_position"] == [[0, 1], [0, 1]]
    assert cs["common-moving"]["external_anchor"]["payload"] == [[0, 1], [1, 1]]


def test_boundary_projection_not_identity(result):
    pairs = {p["group"]: p for p in result["pairs"] if p["group"] != "refined"}
    assert pairs["boundary"]["position_witnesses"] == ["inventory_sequence"]
    assert not pairs["boundary"]["rich_key_equal"]
    assert pairs["boundary-masked"]["rich_witnesses"] == ["inventory_sequence"]
    assert not pairs["fixed-inventory"]["position_key_equal"]
    assert pairs["derivative-masked"]["rich_witnesses"] == ["relative_polynomial"]
    cs = {c["id"]: c["observations"] for c in result["cases"]}
    assert cs["masked-handoff"]["inventory"] == {"access": "withheld", "payload": None}
    assert cs["missing-derivative-excursion"]["relative_derivative"] == {"access": "missing", "payload": None}


def test_rich_key_refines_position_key_and_groups_match(result):
    groups = {c["id"]: c["group"] for c in result["cases"]}
    assert all(not p["rich_key_equal"] or p["position_key_equal"] for p in result["pairs"])
    assert all(groups[p["left"]] == groups[p["right"]] == p["group"] for p in result["pairs"])


def test_pins_and_duplicate_keys():
    raw = (r.FIXTURES / "protocol.json").read_bytes()
    with pytest.raises(ValueError, match="pin"):
        r.load_protocol(raw + b" ", r.digest(raw))
    raw = b'{"version":"0.1","version":"0.1"}'
    with pytest.raises(ValueError, match="duplicate"):
        r.load_protocol(raw, r.digest(raw))


@pytest.mark.parametrize("change", [
    lambda c: c.update(world=[0, True]),
    lambda c: c.update(world=[0, 0]),
    lambda c: c.update(observer=[0, 0, 0, 0, 0, 1]),
    lambda c: c.update(schedule=[]),
    lambda c: c.update(inventory=["part-a"]),
    lambda c: c.update(claim="conscious"),
    lambda c: c["access"].update(anchor="available-ish"),
    lambda c: c["access"].update(anchor="missing"),
    lambda c: c.update(id=""),
])
def test_malformed_rejected(protocol, change):
    p = copy.deepcopy(protocol)
    change(p["cases"][0])
    raw = r.canonical(p)
    with pytest.raises(ValueError):
        r.load_protocol(raw, r.digest(raw))
