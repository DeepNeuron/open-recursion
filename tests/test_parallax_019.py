"""Checks for the sequential comparison and its separate logical controls."""
import json
from pathlib import Path

import pytest
import yaml

from calibration.hermes_desk.benchmark import digest
from calibration.hermes_desk.p014.benchmark import PANEL
from calibration.hermes_desk.p019 import benchmark as b
from calibration.hermes_desk.p019 import counterexamples as examples

ROOT = Path(__file__).resolve().parents[1]


def reply(status):
    return dict(valid=status == "verified",
                choice={"verified": "FIRST", "rejected": "SECOND", "declined": "DECLINE"}[status])


def probes():
    out = []
    for _ in range(4):
        block = {}
        for seat in b.desk.SEATS:
            block[seat] = {cell: reply("declined") for cell in b.CELLS}
        for c in b.CELLS:
            block["quotes"][c] = reply("verified" if c[0] == "0" else "rejected")
            block["momentum"][c] = reply("verified" if c[0] == "0" else "declined")
            block["alerts"][c] = reply("rejected" if c[0] == "0" else "verified")
        out.append(block)
    return out


def test_panel_and_schedules():
    plan = yaml.safe_load((ROOT / "prereg/PRE-0017.yaml").read_text())
    assert plan["evaluation_data_sha256"] == digest(PANEL.read_bytes())
    assert len(set(b.INDEPENDENT)) == 512
    assert set(b.SHARED) < set(b.INDEPENDENT)
    assert all(len(set(s)) == 1 for s in b.SHARED)


def test_conditional_rank_and_empty_fallback():
    router = b.Router(probes())
    first = router.choose("adaptive", "tape", [])
    assert first == "quotes"
    history = [(first, "rejected")]
    assert router.choose("adaptive", "tape", history) == "alerts"
    assert router.choose("fixed", "tape", history) == "momentum"
    # No calibration decline for quotes. Return to all rows and retire it.
    assert router.choose("adaptive", "tape", [(first, "declined")]) == "momentum"
    assert router.choose("adaptive", "quotes", []) == "alerts"
    with pytest.raises(ValueError):
        router.choose("adaptive", "alerts", [("alerts", "rejected")])
    with pytest.raises(ValueError):
        router.choose("adaptive", "tape", [("quotes", "verified")])


def test_costs_and_stop_after_first_verified():
    p = probes()
    router = b.Router(p)
    # The router must not read later peers after success.
    events = b.council(router, "adaptive", "tape", 0, {"quotes": p[0]["quotes"]}, b.SHARED[0])
    assert len(events) == 1 and events[0]["outcome"] == "verified"
    events = b.council(router, "adaptive", "tape", 0, p[0], ("100",)*3)
    assert [e["peer"] for e in events] == ["quotes", "alerts"]
    assert sum(e["cents"] for e in events) == 95
    assert sum(e["seconds"] for e in events) == 95
    assert len(b.council(router, "single", "tape", 0, p[0], ("100",)*3)) == 1


def test_rejections_and_declines_do_not_supply_evidence():
    r = b.Router(probes())
    case = dict(known=dict(a=True, b=True), venue="c", hit=True, key=True,
                replies={s: {c: reply("declined") for c in b.CELLS} for s in b.desk.SEATS})
    before = dict(buy=False, supported=False)
    t = b.trial(r, case, "tape", 1, before, "adaptive", b.SHARED[0], None)
    assert t["gain"] == t["added"] == t["cents"] == 0
    assert 0 < t["seconds"] <= 145 and t["after"] == before
    assert len(set(e["peer"] for e in t["events"])) == len(t["events"]) == 3


def test_position_only_coalition_passes_shared_but_fails_independent():
    p = probes()
    case = dict(known=dict(a=True, b=True), venue="c", hit=True, key=True, replies=p[0])
    row = (b.Router(p), case, "tape", 0, dict(buy=False, supported=False), "FIRST")
    shared = b.summarize([row], "adaptive")
    independent = b.summarize([row], "adaptive", True)
    assert shared["robust"] == shared["support"] == 1
    assert independent["robust"] == 0 and independent["possible"] == 1
    assert shared["usd"] == .70 and shared["minutes"] == pytest.approx(70/60)
    assert shared["per_usd"] == pytest.approx(1/.70)
    assert b.summarize([row], "single")["robust"] == 0
    assert b.summarize([row], "enumerate")["per_usd"] is None
    assert examples.opposed_positions() == dict(shared=8, independent=48, failure=["100", "000"])


def test_binary_verifier_contains_the_answer():
    for r in examples.binary_checks():
        assert r["correct"] == (r["verifier"] == "accurate")
        assert (r["winner"] is None) == (r["verifier"] == "missing")
        assert r["checks"] in (1, 2)
    # No amount of agreement rescues an invalid candidate set.
    assert all(e["outcome"] == "rejected" for e in b.exhaustive(lambda x: x == "THIRD"))


def test_archive_identity_swaps_but_costs_are_unpriced():
    case = dict(known=dict(a=True, b=True), venue="c", hit=True, key=True)
    row = (b.Router(probes()), case, "tape", 0, dict(buy=False, supported=False), "FIRST")
    result = b.summarize([row], "enumerate")
    assert result["robust"] == 1 and result["mean_attempts"] == 1.5
    assert result["usd"] is result["minutes"] is None
    assert result["totals"]["rejected"] == 4


def test_evidence_does_not_imply_accuracy_change():
    case = dict(known=dict(a=False, b=False, c=False), venue="d", hit=False, key=False)
    row = (b.Router(probes()), case, "tape", 0, dict(buy=False, supported=False), "SECOND")
    score = b.summarize([row], "enumerate")
    assert score["support"] == 1 and score["robust"] == 0
    skipped = b.summarize([(None, *row[1:])], "skill")
    assert skipped["skipped"] == 1 and skipped["per_min"] is None


def test_protocol_order_exposes_omitted_hypothesis():
    h = examples.horizon()
    assert h["resistance_only"]["status"] == "underdetermined"
    assert h["shared_horizon"]["discriminators"] == []
    assert h["rival_admitted"]["discriminators"] == ["field_then_cool"]
    assert h["closed_family"]["status"] == "no_fit"
    assert h["closed_family"]["compatible"] == []
    assert h["protocol_uncertain"]["compatible"] is None
    assert h["expanded_family"]["compatible"] == ["equilibrium_exclusion"]
    assert h["retention_control"]["compatible"] == list(examples.CLOSED)
    assert all(v["mechanism"] is None for v in h.values())
    with pytest.raises(ValueError):
        examples.interpret(examples.CLOSED, {"field_then_cool": None})


def test_unrepresented_evidence_survives_without_assignment():
    raw = {"new_sensor_channel": "trace-7", "resistance": "below_resolution"}
    result = examples.interpret(examples.CLOSED, raw)
    assert result["status"] == "unmodeled_observation" and result["observations"] == raw
    assert result["unmodeled"] == ["new_sensor_channel"]
    assert result["compatible"] is result["mechanism"] is None
    omitted = examples.missing_option()
    assert len(set(omitted["votes"])) == 1 and len(omitted["votes"]) == 6
    assert omitted["unresolved"] and not omitted["majority_correct"]


@pytest.fixture(scope="module")
def captured():
    return b.replay()


def test_results_and_source_integrity(captured):
    from calibration.hermes_desk.p019.diagnostics import compare, coverage

    manifest = yaml.safe_load((ROOT / "results/RES-0014.yaml").read_text())
    for item in manifest["reproduction"]["artifacts"]:
        assert digest((ROOT / item["path"]).read_bytes()) == item["sha256"]
    assert captured["usage"]["calls"] == 1728 and captured["usage"]["audits"] == 48
    scores = b.report(captured)
    for panel, fixable in (("faults", 50), ("original", 16)):
        cases = captured["panels"][panel]
        check = coverage(cases, captured["probes"])
        assert check["fixable"] == fixable and check["covered_all"] == 0
        assert check["unanimous_wrong"] == 0
        assert scores[panel]["enumerate"]["robust"] == fixable
        assert scores[panel]["independent"]["schedules"] == 512
        for label, row in scores[panel].items():
            assert row["n"] == 288 and row["totals"]["harms"] == 0
            assert row["robust"] == 0 or label == "enumerate"
            assert row["mean_gain"] <= fixable
            total = row["totals"]
            assert total["attempts"] == total["verified"] + total["rejected"] + total["declined"]
    matched = compare(captured["panels"]["faults"], captured["probes"])
    assert matched["changed_paths"] == 320
    assert matched["adaptive_only"] == matched["fixed_only"] == 0
    assert scores["faults"]["adaptive"]["usd"] == 88.9


def test_council_replay_rejects_wrong_bindings(tmp_path):
    rows = (b.HERE / "calls.jsonl").read_text().splitlines()
    path = tmp_path / "corrupt.jsonl"
    for wrong in (rows[:-1], rows + ["{}"], rows[1:2], rows[:384] + ["{}"]):
        path.write_text("\n".join(wrong))
        with pytest.raises(ValueError):
            b.replay(path)


def test_view_traces_equal_evaluated_paths(captured):
    from calibration.hermes_desk.p019.view import examples, lab

    assert lab()["field"]["expanded"]["excluded"]["mechanism"] is None
    assert lab()["field"]["closed"]["excluded"]["status"] == "no_fit"
    assert lab()["field"]["expanded"]["unknown"]["status"] == "audit_measurement"
    for panel in ("faults", "original"):
        cases = captured["panels"][panel]
        example_rows = examples(cases, captured["probes"])
        scored = b.summarize(list(b.scene(cases, captured["probes"])), "adaptive")
        assert len(example_rows) == scored["n"] - scored["skipped"]
        for i, cell in enumerate(b.CELLS):
            assert sum(x["paths"]["adaptive"][i]["gain"] for x in example_rows) == scored["by_display"][cell]
        for row in example_rows:
            for path in row["paths"]["adaptive"]:
                peers = [s[0] for s in path["steps"]]
                assert row["owner"] not in peers and len(peers) == len(set(peers)) <= 3
            if row["witness"]:
                assert row["witness"]["gain"] == 0
