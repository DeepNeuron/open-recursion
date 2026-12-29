import copy
from itertools import permutations

import pytest

from calibration.runiversic.invariants import instrument as r


@pytest.fixture
def protocol():
    return r.load_protocol((r.FIXTURES / "protocol.json").read_bytes(),
                           (r.FIXTURES / "protocol.sha256").read_text().strip())


@pytest.fixture
def cases():
    return {c["id"]: c for c in r.verify()["cases"]}


def test_frozen_report(cases):
    assert len(cases) == 9
    assert sum(len(c["forward_squares"]) for c in cases.values()) == 54
    assert sum(len(c["loops"]) for c in cases.values()) == 45
    assert {c["id"] for c in cases.values() if c["connection_compatibility"] == "passed"} == {
        "identity", "gauge-relabel", "surjective-quotient", "non-surjective-map"}
    assert all(c["phenomenological_identity"] == "unidentified" for c in cases.values())


def test_gauge_invariants(cases):
    c = cases["gauge-relabel"]
    k = c["loops"]["K"]
    assert k["source"]["permutation"] == [1, 0, 3, 2]
    assert k["target"]["permutation"] == [2, 3, 0, 1]
    assert k["source"]["cycle_lengths"] == k["target"]["cycle_lengths"] == [2, 2]
    assert k["source"]["fixed_points"] == k["target"]["fixed_points"] == 0
    assert k["source"]["order"] == k["target"]["order"] == 2
    assert all(l["transport_square"]["status"] == "passed" for l in c["loops"].values())
    assert c["source_orbits"]["sizes"] == c["target_orbits"]["sizes"] == [4]
    assert all(x["source_distinguishes"] and x["target_distinguishes"] for x in c["order_contrast"])


def test_quotient_erases_holonomy(cases):
    c = cases["surjective-quotient"]
    k = c["loops"]["K"]
    assert c["connection_compatibility"] == "passed"
    assert all(m["surjective"] and not m["bijective"] for m in c["maps"])
    assert k["transport_square"]["status"] == "passed"
    assert k["source"]["identity"] is False and k["target"]["identity"] is True
    assert k["target"]["cycle_lengths"] == [1, 1]
    assert all(x["source_distinguishes"] and not x["mapped_distinguishes"] and
               not x["target_distinguishes"] for x in c["order_contrast"])
    assert c["target_orbits"]["sizes"] == [2]
    assert c["mapped_orbits"][0]["is_target_orbit"] is True


def test_non_surjective_unconstrained_orbit(cases):
    c = cases["non-surjective-map"]
    assert c["connection_compatibility"] == "passed"
    assert all(not m["surjective"] and not m["bijective"] for m in c["maps"])
    assert c["target_orbits"]["orbits"] == [[0, 1], [2, 3]]
    assert c["mapped_orbits"] == [{"source_orbit": [0, 1, 2, 3], "image": [0, 1], "is_target_orbit": True}]


def test_loop_agreement_cannot_certify_edge_squares(cases):
    c = cases["cancelled-edge-defect"]
    assert c["connection_compatibility"] == "failed"
    assert [e["status"] for e in c["forward_squares"]] == ["failed", "failed", "passed", "passed", "passed", "passed"]
    assert all(l["transport_square"]["status"] == "passed" for l in c["loops"].values())
    assert all(l["source"] == l["target"] for l in c["loops"].values())


def test_missing_transport_and_correspondence(cases):
    a, b = cases["missing-transport"], cases["missing-correspondence"]
    assert a["connection_compatibility"] == b["connection_compatibility"] == "unknown"
    assert a["loops"]["K"]["target"] is None
    assert a["loops"]["K"]["transport_square"]["status"] == "unknown"
    assert a["target_orbits"] is None
    assert b["loops"]["K"]["target"] == b["loops"]["K"]["source"]
    assert b["loops"]["K"]["transport_square"]["status"] == "passed"
    assert b["forward_squares"][0]["status"] == "unknown"
    assert b["maps"][1]["bijective"] is None


def test_changed_and_incompatible(cases):
    assert cases["changed-loop"]["connection_compatibility"] == "failed"
    assert cases["changed-loop"]["loops"]["K"]["transport_square"]["status"] == "failed"
    assert cases["incompatible-quotient"]["connection_compatibility"] == "failed"
    assert cases["incompatible-quotient"]["loops"]["K"]["transport_square"]["status"] == "passed"


def test_conjugacy_exhaustive_small_permutations():
    for p in permutations(range(4)):
        p = list(p)
        for g in permutations(range(4)):
            g = list(g)
            q = r.compose(r.compose(r.inverse(g), p), g)
            assert r.square(p, q, g, g)["status"] == "passed"
            a, b = r.profile(p), r.profile(q)
            assert {k: v for k, v in a.items() if k != "permutation"} == {
                k: v for k, v in b.items() if k != "permutation"}


def test_pins_and_duplicate_keys():
    raw = (r.FIXTURES / "protocol.json").read_bytes()
    with pytest.raises(ValueError, match="pin"):
        r.load_protocol(raw + b" ", r.digest(raw))
    raw = b'{"scope":"synthetic-offline","scope":"synthetic-offline"}'
    with pytest.raises(ValueError, match="duplicate"):
        r.load_protocol(raw, r.digest(raw))


@pytest.mark.parametrize("change", [
    lambda c: c.update(target_size=True),
    lambda c: c.update(target_size=3),
    lambda c: c["target_edges"].__setitem__(0, [0, 0, 1, 2]),
    lambda c: c["target_edges"].__setitem__(0, [False, 1, 2, 3]),
    lambda c: c["maps"].__setitem__(0, [0, 1, 2, 4]),
    lambda c: c["maps"].__setitem__(0, [0, 1, 2, True]),
    lambda c: c["maps"].__setitem__(0, [0, 1]),
    lambda c: c["target_edges"].pop(),
    lambda c: c.update(id=""),
])
def test_malformed_rejected(protocol, change):
    p = copy.deepcopy(protocol)
    change(p["cases"][0])
    raw = r.canonical(p)
    with pytest.raises(ValueError):
        r.load_protocol(raw, r.digest(raw))
