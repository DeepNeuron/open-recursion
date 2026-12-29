import copy

import pytest

from calibration.runiversic import instrument as r


@pytest.fixture
def protocol():
    return r.load_protocol((r.FIXTURES / "protocol.json").read_bytes(),
                           (r.FIXTURES / "protocol.sha256").read_text().strip())


def test_frozen_report_and_cases():
    report = r.verify()
    assert len(report["cases"]) == 19
    assert len(report["pairs"]) == 15
    assert report["phenomenological_identification"] == "not-performed"
    assert all(c["profile"]["phenomenological_time"] == "unidentified" for c in report["cases"])


def test_report_and_full_witnesses():
    pairs = r.verify()["pairs"]
    assert {p["group"] for p in pairs if p["report_witnesses"]} == {
        "activity", "elapsed", "masked", "logical-label"}
    assert {p["group"] for p in pairs if p["full_witnesses"]} == {"masked", "logical-label"}
    by_group = {p["group"]: p for p in pairs if p["report_witnesses"]}
    assert by_group["activity"]["report_witnesses"] == ["scoped_count", "scoped_sequence"]
    assert by_group["elapsed"]["report_witnesses"] == ["external_elapsed"]
    assert by_group["masked"]["full_witnesses"] == ["scoped_count", "scoped_sequence"]
    assert by_group["logical-label"]["full_witnesses"] == ["arbitrary_label"]
    assert all(not p["full_key_equal"] or p["report_key_equal"] for p in pairs)


def test_clock_and_computation_separate():
    by_id = {c["id"]: c for c in r.verify()["cases"]}
    for id, count, mismatch in [("idle", 0, False), ("active", 5, False),
                                ("short", 2, False), ("long", 2, True)]:
        p = by_id[id]["profile"]
        assert p["complete_scoped_count"] == count
        assert p["scoped_zero"] == (count == 0)
        assert p["report_clock_mismatch"] is mismatch


def test_masked_and_entire_access_states():
    by_id = {c["id"]: c for c in r.verify()["cases"]}
    for id in ("masked-idle", "masked-active"):
        c = by_id[id]
        assert c["observations"]["trace"]["counts"] == [0, None, 0]
        assert c["profile"]["observed_windows"] == 2
        assert c["profile"]["observed_lower_bound"] == 0
        assert c["profile"]["scoped_zero"] is None
        assert c["profile"]["complete_scoped_count"] is None
    for state in ("missing", "withheld"):
        c = by_id["trace-" + state]
        assert c["observations"]["trace"] == {"access": state, "counts": None}
        assert c["profile"]["observed_lower_bound"] is None
        assert c["profile"]["scoped_zero"] is None
        assert by_id["clock-" + state]["profile"]["report_clock_mismatch"] is None
        assert by_id["report-" + state]["profile"]["report_clock_mismatch"] is None


def test_memory_access_not_erasure():
    by_id = {c["id"]: c["observations"]["retrieval"] for c in r.verify()["cases"]}
    assert by_id["retrieved"] == {"access": "available", "retrieved": True}
    assert by_id["not-retrieved"] == {"access": "available", "retrieved": False}
    assert by_id["memory-withheld"] == {"access": "withheld", "retrieved": None}
    assert by_id["memory-missing"] == {"access": "missing", "retrieved": None}


def test_no_cross_group_matching(protocol):
    pairs = r.evaluate(protocol)["pairs"]
    groups = {c["id"]: c["group"] for c in protocol["cases"]}
    assert all(groups[p["left"]] == groups[p["right"]] == p["group"] for p in pairs)
    assert len({(p["left"], p["right"]) for p in pairs}) == len(pairs)


def test_pin_and_duplicate_keys():
    raw = (r.FIXTURES / "protocol.json").read_bytes()
    with pytest.raises(ValueError, match="pin"):
        r.load_protocol(raw + b" ", r.digest(raw))
    raw = b'{"version":"0.1","version":"0.1"}'
    with pytest.raises(ValueError, match="duplicate"):
        r.load_protocol(raw, r.digest(raw))


@pytest.mark.parametrize("change", [
    lambda c: c["world"].update(counts=[0, True, 0]),
    lambda c: c["world"].update(elapsed=0),
    lambda c: c["world"].update(label="conscious"),
    lambda c: c["access"].update(trace="withheld"),
    lambda c: c["access"].update(trace_mask=[1, 0, 1]),
    lambda c: c["access"].update(report="missing"),
    lambda c: c["access"].update(memory="withheld"),
    lambda c: c.update(report=False),
    lambda c: c.update(memory=1),
    lambda c: c.update(id=""),
])
def test_malformed_protocol_rejected(protocol, change):
    p = copy.deepcopy(protocol)
    change(p["cases"][0])
    raw = r.canonical(p)
    with pytest.raises(ValueError):
        r.load_protocol(raw, r.digest(raw))


def test_observational_projection_no_hidden_payload(protocol):
    masked = next(c for c in protocol["cases"] if c["id"] == "masked-active")
    o = r.observe(masked)
    assert o["trace"]["counts"] == [0, None, 0]
    assert "label" not in o and "world" not in o
    hidden = copy.deepcopy(masked)
    hidden["world"].update(counts=[0, 999, 0], label="B")
    assert r.observe(hidden) == o
