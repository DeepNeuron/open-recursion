import copy

import pytest

from calibration.runiversic.physical_realization import instrument as r


@pytest.fixture
def protocol():
    return r.load_protocol((r.FIXTURES / "protocol.json").read_bytes(),
                           (r.FIXTURES / "protocol.sha256").read_text().strip())


@pytest.fixture
def cases():
    return {c["id"]: c for c in r.verify()["cases"]}


def test_frozen_report(cases):
    assert len(cases) == 8
    assert sum(len(c["nodes"]) for c in cases.values()) == 23
    assert sum(len(c["comparisons"]) for c in cases.values()) == 15
    assert sum(len(c["endpoint_comparisons"]) for c in cases.values()) == 8
    assert r.verify()["identity_verdict"] == "not-performed"
    assert all(c["phenomenological_identity"] == "unidentified" for c in cases.values())


def test_turnover_has_no_common_endpoint_but_supported_chain(cases):
    c = cases["turnover"]
    first, second = c["comparisons"]
    assert first["inventory_comparison"]["overlap"] == {"numerator": 1, "denominator": 5}
    assert second["inventory_comparison"]["overlap"] == {"numerator": 2, "denominator": 4}
    endpoint = c["endpoint_comparisons"][0]
    assert endpoint["inventory_comparison"]["overlap"] == {"numerator": 0, "denominator": 6}
    assert endpoint["declared_chain_support"] is True
    assert endpoint["report_comparison"]["both_claim_continuation"] is True


def test_handoff_and_reset_separate(cases):
    h, reset = [cases[k]["comparisons"][0] for k in ("handoff", "reset")]
    assert h["inventory_comparison"]["overlap"] == {"numerator": 0, "denominator": 8}
    assert h["inventory_comparison"]["role_set_equal"] is True
    assert h["declared_state_lineage_support"] is True
    assert reset["inventory_comparison"]["overlap"] == {"numerator": 4, "denominator": 4}
    assert reset["declared_state_lineage_support"] is False
    assert cases["reset"]["endpoint_comparisons"][0]["declared_chain_support"] is False
    assert h["report_comparison"] == reset["report_comparison"]


def test_replay_and_restored_gap(cases):
    replay = cases["replay"]["comparisons"][0]
    restored = cases["restore-gap"]["comparisons"][0]
    assert replay["declared_state_lineage_support"] is False
    assert replay["report_comparison"]["both_claim_continuation"] is True
    assert restored["declared_state_lineage_support"] is True
    assert restored["skipped_ticks"] == 1
    assert cases["restore-gap"]["endpoint_comparisons"][0]["skipped_ticks"] == 1


def test_fork_preserved(cases):
    c = cases["fork"]
    assert c["supported_branches"] == [{"source": "b", "successor_tick": 2, "successors": ["c", "d"]}]
    assert {e["endpoint"] for e in c["endpoint_comparisons"]} == {"c", "d"}
    assert all(e["declared_chain_support"] is True for e in c["endpoint_comparisons"])


def test_inaccessible_is_unknown_not_zero(cases):
    c = cases["inaccessible"]
    for e in c["comparisons"]:
        assert e["inventory_comparison"] is None
        assert e["report_comparison"] is None
        assert e["declared_state_lineage_support"] is None
    assert c["nodes"][1]["inventory"] == {"access": "missing", "components": None}
    assert c["nodes"][2]["inventory"] == {"access": "withheld", "components": None}
    assert c["endpoint_comparisons"][0]["declared_chain_support"] is None


def test_role_assignments_and_noncontinuation_agreement(cases):
    e, second = cases["role-change"]["comparisons"]
    inv = e["inventory_comparison"]
    assert inv["overlap"] == {"numerator": 4, "denominator": 4}
    assert inv["role_set_equal"] is True
    assert inv["role_assignment_equal"] is False
    assert inv["common_roles_changed"] == ["cpu-a", "gpu-a"]
    assert second["report_comparison"] == {"claims_equal": True, "both_claim_continuation": False}


def test_pins_and_duplicate_keys():
    raw = (r.FIXTURES / "protocol.json").read_bytes()
    with pytest.raises(ValueError, match="pin"):
        r.load_protocol(raw + b" ", r.digest(raw))
    raw = b'{"version":"0.1","version":"0.1"}'
    with pytest.raises(ValueError, match="duplicate"):
        r.load_protocol(raw, r.digest(raw))


@pytest.mark.parametrize("change", [
    lambda c: c["nodes"][0].update(tick=True),
    lambda c: c["nodes"][0]["inventory"].update(access="withheld"),
    lambda c: c["nodes"][0]["report"].update(access="missing"),
    lambda c: c["nodes"][0]["inventory"]["components"].append(c["nodes"][0]["inventory"]["components"][0]),
    lambda c: c["nodes"][0]["inventory"]["components"][0].update(role="conscious"),
    lambda c: c["nodes"][1].update(id="a"),
    lambda c: c["edges"][0].update(source="c"),
    lambda c: c["edges"][0].update(target="absent"),
    lambda c: c["edges"].pop(),
    lambda c: c["edges"][1].update(source="a"),
    lambda c: c["edges"][1].update(target="b"),
    lambda c: c["edges"][0].update(relation="identical-subject"),
])
def test_malformed_rejected(protocol, change):
    p = copy.deepcopy(protocol)
    change(p["cases"][0])
    raw = r.canonical(p)
    with pytest.raises(ValueError):
        r.load_protocol(raw, r.digest(raw))
