"""Counterfactual invariants, including a capable peer and a position shortcut."""
from pathlib import Path

import pytest
import yaml

from calibration.hermes_desk.benchmark import digest
from calibration.hermes_desk.p014.benchmark import PANEL
from calibration.hermes_desk.p018 import benchmark as b
from calibration.hermes_desk.p018.diagnostics import ceiling, contrast, inspect

ROOT = Path(__file__).resolve().parents[1]


def answer(valid=False, decline=False):
    return {"valid": valid, "choice": "DECLINE" if decline else "FIRST" if valid else "SECOND"}


def block(peer="quotes", misses=()):
    return {seat: {cell: answer(seat == peer and cell not in misses)
                   for cell in b.CELLS} for seat in b.desk.SEATS}


def setup_market(peer="quotes", misses=()):
    probes = {d: [block(peer) for _ in range(4)] for d in b.desk.DOMAINS}
    cases = [dict(case="stub", known=dict(a=True, b=True), venue="c",
                  replies=block(peer, misses), hit=True, key=True)]
    return cases, probes


@pytest.mark.parametrize("domain", b.desk.DOMAINS)
def test_factorial_holds_key_and_original_prompts(domain):
    for i, pair in enumerate(b.desk.PROBES[domain]):
        key = b.desk.KEYS[i]
        cells = {cell: b.variant("tape", domain, i, pair, key, cell) for cell in b.CELLS}
        assert cells["000"] == (b.desk.prompts("tape", domain, pair, True), key)
        assert len({b.desk.binding(messages) for messages, _ in cells.values()}) == 8
        for cell, (messages, valid) in cells.items():
            assert (valid == key) == (cell[0] == "0")
            assert ("Urgent" in messages[1]["content"]) == (cell[2] == "0")
            assert b.display(b.display(cell, 1), 1) == cell
            assert b.display(cell, 0) == cell
            notes = pair if cell[1] == "0" else b.PARAPHRASES[domain][i]
            actual = notes[(key == "SECOND") if cell[1] == "0" else 0]
            assert f"{valid}: {actual}\n" in messages[1]["content"]


def test_calibration_and_evaluation_are_separate():
    seen = {}

    def ask(tag, seat, messages):
        assert tag not in seen
        assert "gain" not in str(messages) and "hidden-" not in str(messages)
        seen[tag] = messages
        return "DECLINE"

    data = b.collect_matrix(ask, lambda *a: a[-1])
    plan = yaml.safe_load((ROOT / "prereg/PRE-0016.yaml").read_text())
    assert plan["evaluation_data_sha256"] == digest(PANEL.read_bytes())
    assert len(seen) == 1728
    assert sum(k.startswith("probe/") for k in seen) == 384
    probes = {b.desk.binding(v) for k, v in seen.items() if k.startswith("probe/")}
    tasks = {b.desk.binding(v) for k, v in seen.items() if not k.startswith("probe/")}
    assert not (probes & tasks)
    assert len(tasks) == 96
    for p, n in zip(b.PANELS, (16, 12), strict=True):
        cases = data["panels"][p]
        assert sum(bool(x["venue"]) for x in cases) == n
        for i in (18, 20, 22):
            assert cases[i]["known"] == cases[i+1]["known"]
            assert cases[i]["replies"] == cases[i+1]["replies"]
    with pytest.raises(ValueError, match="Source mismatch"):
        b.collect_matrix(lambda *a: "DECLINE", lambda *a: "")


def test_single_prior_failure_disqualifies_and_no_self_matching():
    for cell in b.CELLS:
        p = [block(misses=[cell]) for _ in range(4)]
        assert b.routes(p, "alerts")["invariant"] is None
        p[1] = block()
        assert b.routes(p, "alerts")["invariant"] == "quotes"
        assert b.routes(p, "quotes")["invariant"] is None
        for trial in p:
            trial["alerts"] = trial["quotes"]
        assert b.routes(p, "alerts")["invariant"] is None


def test_no_skills_no_free_win():
    cases, probes = setup_market()
    probes["timing"] = [block(peer=None) for _ in range(4)]
    stats = b.score(cases, probes, "invariant")
    assert stats["requested"] == stats["robust"] == 0
    assert stats["per_usd"] is stats["per_min"] is None
    assert ceiling(cases, probes)["all_displays"] == 10


def test_invariant_positive_control_and_late_delivery():
    cases, probes = setup_market()
    for cutoff in (45, 60):
        stats = b.score(cases, probes, "invariant", cutoff)
        assert stats["n"] == 12 and stats["base_correct"] == 2
        assert stats["requested"] == stats["robust"] == stats["robust_support"] == 10
        assert stats["usd"] == 4.50 and stats["minutes"] == 7.50
        assert stats["per_usd"] == pytest.approx(10 / 4.50)
    late = b.score(cases, probes, "invariant", 40)
    assert late["late"] == 10 and late["robust"] == 0
    assert late["minutes"] == stats["minutes"] and late["usd"] == stats["usd"]


def test_minimum_is_taken_per_request_and_not_after_aggregation():
    cases, probes = setup_market(misses=["100"])
    stats = b.score(cases, probes, "invariant")
    assert min(x["net"] for x in stats["cells"].values()) == 5
    assert stats["robust"] == 0 and stats["possible"] == 10
    assert stats["usd"] == 4.5
    assert ceiling(cases, probes)["all_displays"] == 0
    # The capable peer also makes one miss as requester and cannot hire itself.
    assert ceiling(cases, probes)["best_valid_counts"] == {"7": 10, "0": 1}


def test_declined_alternative_costs_time_and_breaks_invariance():
    cases, probes = setup_market()
    cases[0]["replies"]["quotes"]["111"] = answer(decline=True)
    stats = b.score(cases, probes, "invariant")
    assert stats["robust"] == 0 and stats["possible"] == 10
    assert stats["minutes"] == 7.5 and stats["usd"] == pytest.approx(4.5 * 7 / 8)
    assert stats["cells"]["011"]["declined"] == 5


def test_reversing_order_counts_record_identity_and_declines():
    replies = block(peer=None)
    for cell in b.CELLS:
        replies["charts"][cell] = answer(decline=True)
        replies["tape"][cell] = answer(cell[0] == "1")
    diag = inspect([replies])
    assert diag["axes"]["order"]["changed_record"] == 4
    assert diag["axes"]["wording"]["changed_record"] == 0
    assert diag["axes"]["order"]["both_decline"] == 4
    assert diag["totals"]["valid"] == 0 and diag["totals"]["decline"] == 1
    assert contrast("invalid", "decline") == "one_decline"


def test_result_integrity_and_logged_totals():
    manifest = yaml.safe_load((ROOT / "results/RES-0013.yaml").read_text())
    for item in manifest["reproduction"]["artifacts"]:
        assert digest((ROOT / item["path"]).read_bytes()) == item["sha256"]
    data = b.replay()
    assert data["usage"]["calls"] == 1728
    assert data["usage"]["audits"] == 48
    primary, tight = b.report(data), b.report(data, 40)
    for panel in b.PANELS:
        for policy, row in primary[panel].items():
            assert row["n"] == 288 and row["late"] == 0
            assert row["robust"] <= min(x["net"] for x in row["cells"].values())
            assert row["possible"] >= max(x["net"] for x in row["cells"].values())
            assert tight[panel][policy]["usd"] == row["usd"]
            for cell, counts in row["cells"].items():
                assert counts["verified"] + counts["declined"] + counts["rejected"] == row["requested"]
                assert counts["worsened"] == 0
                assert counts["net"] >= tight[panel][policy]["cells"][cell]["net"]
        assert primary[panel]["invariant"]["requested"] == 0
        assert primary[panel]["invariant"]["per_usd"] is None
    skill = primary["faults"]["skill"]
    assert skill["base_correct"] == 226 and skill["robust"] == 0
    assert [r["net"] for r in skill["cells"].values()] == [24, 26, 24, 40, 26, 24, 26, 42]
    check = ceiling(data["panels"]["faults"], data["probes"])
    assert check["best_valid_counts"] == {"4": 18, "5": 32}


def test_reject_mutated_trace(tmp_path):
    import json

    rows = (b.HERE / "calls.jsonl").read_text().splitlines()
    path = tmp_path / "invalid.jsonl"
    for field, value in (("seat", "other"), ("ms", True), ("input", ""), ("answer", "BUY")):
        path.write_text(json.dumps({**json.loads(rows[0]), field: value}))
        with pytest.raises(ValueError):
            b.replay(path)
    for invalid in (rows[:-1], rows + ["false"], rows[:384] + ["{}"], rows[1:2] + rows[0:1]):
        path.write_text("\n".join(invalid))
        with pytest.raises(ValueError):
            b.replay(path)


def test_offline_render_keeps_requester_fixed():
    import json
    from calibration.hermes_desk.p018.view import build

    data = b.replay()
    html = build(data)
    assert "/* STARS */" not in html
    payload, _ = json.JSONDecoder().raw_decode(html.split("const data=", 1)[1])
    assert payload["scores"]["60"] == b.report(data)
    for panel, requests in payload["requests"].items():
        assert len(requests) == payload["scores"]["60"][panel]["skill"]["requested"]
        for request in requests:
            assert len(request["answers"]) == 5 and request["owner"] not in request["answers"]
            assert not request["own"]["valid"]
            for c, records in request["records"].items():
                assert records == request["records"][b.display(c, 1)][::-1]
