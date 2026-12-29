"""Offline invariants for the matched six-seat experiment."""
import json
from pathlib import Path

import pytest
import yaml

from calibration.hermes_desk.benchmark import digest
from calibration.hermes_desk.p014.benchmark import PANEL
from calibration.hermes_desk.p017 import benchmark as desk

ROOT = Path(__file__).resolve().parents[1]


def test_frozen_panel_and_eligibility():
    plan = yaml.safe_load((ROOT / "prereg/PRE-0015.yaml").read_text())
    assert plan["evaluation_data_sha256"] == digest(PANEL.read_bytes())
    for condition, count in (("faults", 16), ("original", 12)):
        known = [desk.initial(*desk.render(case, condition)) for case in desk.CASES]
        assert sum(desk.target(k) is not None for k in known) == count
        for i in (18, 20, 22):
            assert known[i] == known[i+1]
            assert desk.target(known[i]) == desk.target(known[i+1]) == "c"


@pytest.mark.parametrize("yes,no,eligible", [(0, 0, False), (2, 0, True), (2, 3, True),
                                              (0, 3, True), (3, 1, False), (2, 4, False)])
def test_one_record_boundary(yes, no, eligible):
    known = dict(zip("abcdef", [True]*yes + [False]*no))
    assert (desk.target(known) is not None) == eligible


def test_pairwise_rescue_differs_from_standalone_skill():
    history = {seat: [False]*8 for seat in desk.SEATS}
    history["tape"] = [True]*6 + [False]*2
    history["quotes"] = [True]*6 + [False]*2
    history["alerts"] = [False]*6 + [True]*2
    assert desk.rank(history, "tape", "skill") == "quotes"
    assert desk.rank(history, "tape", "complement") == "alerts"
    assert desk.rank(history, "quotes", "cheapest") != "quotes"
    with pytest.raises(ValueError):
        desk.rank({}, "tape", "complement")


def test_order_reversal_remaps_record_identity():
    notes, key = desk.oriented(("fresh", "old"), "FIRST", True)
    assert (notes, key) == (("old", "fresh"), "SECOND")
    assert desk.oriented(notes, key, True) == (("fresh", "old"), "FIRST")


def test_marginal_costs_and_no_double_counting():
    before = desk.state({"a": True, "b": True}, "c", False, True)
    after = desk.state({"a": True, "b": True}, "c", True, True)
    assert not before["buy"] and after["buy"] and after["supported"]
    for choice, ok, fee in (("DECLINE", False, 0), ("FIRST", False, 45), ("SECOND", True, 45)):
        ans = desk.consult("tape", "quotes", dict(choice=choice, valid=ok), before, after)
        assert ans["seconds"] == 45 and ans["cents"] == fee and ans["buy"] == ok
    with pytest.raises(ValueError):
        desk.consult("tape", "tape", {}, before, after)
    with pytest.raises(ValueError):
        desk.state({"a": True}, "a", True, True)


def test_frozen_own_reply_and_no_selection_on_test_answers():
    history = {d: {seat: [False]*8 for seat in desk.SEATS} for d in desk.DOMAINS}
    pair = [{s: dict(valid=bool(i), choice="FIRST") for s in desk.SEATS} for i in range(2)]
    worlds = desk.compare({"a": True, "b": True}, "c", pair, True, history)
    assert len(worlds) == 12
    for world in worlds:
        if world["flip"] == 1:
            assert not world["peers"] and not any(world["routes"].values())
            continue
        same = desk.outcome(world, "skill", "same")
        flip = desk.outcome(world, "skill", "reversed")
        assert same["peer"] == flip["peer"] != world["owner"]
        assert not same["buy"] and flip["buy"]
        assert len(world["peers"]["same"]) == 5
    rows = [dict(key=True, worlds=worlds)]
    assert desk.totals(rows, "self", "same")["net_per_minute"] is None
    assert desk.totals(rows, "skill", "reversed")["net"] == 6
    assert desk.totals([dict(key=False, worlds=worlds)], "skill", "reversed")["net"] == -6


def test_supported_wait_is_not_an_accuracy_increase():
    history = {d: {seat: [False]*8 for seat in desk.SEATS} for d in desk.DOMAINS}
    pair = [{s: dict(valid=bool(i), choice="SECOND") for s in desk.SEATS} for i in range(2)]
    worlds = desk.compare(dict.fromkeys("abc", False), "d", pair, False, history)
    stats = desk.totals([dict(key=False, worlds=worlds)], "cheapest", "reversed")
    assert stats["new_support"] == 6 and stats["net"] == 0 and stats["net_per_usd"] == 0


def test_archive_binding_hides_number_and_preserves_twins():
    seen = []

    def ask(token, seat, messages):
        seen.append(messages)
        return "FIRST 70"

    first, hit = desk.matrix(ask, desk.CASES[18], "faults", "c")
    second, other = desk.matrix(ask, desk.CASES[19], "faults", "c")
    assert first == second and hit != other
    assert seen[:12] == seen[12:]
    assert all("hidden-" not in str(prompt) and "gain" not in str(prompt) for prompt in seen)


def test_manifest_and_live_replay():
    manifest = yaml.safe_load((ROOT / "results/RES-0012.yaml").read_text())
    for item in manifest["reproduction"]["artifacts"]:
        assert digest((ROOT / item["path"]).read_bytes()) == item["sha256"]
    run = desk.replay()
    assert run["usage"] == dict(calls=432, audits=48, ms=144206, in_tokens=35748, out_tokens=1959)
    for name, base, same, reverse in (("faults", 226, [32, 24, 24], [18, 26, 14]),
                                      ("original", 260, [10, 8, 8], [6, 8, 4])):
        for order, gains in zip(desk.ORDERS, (same, reverse), strict=True):
            rows = run[name]["scores"][order]
            for policy, net in zip(desk.POLICIES, [0, *gains], strict=True):
                row = rows[policy]
                assert row["correct"] == base + net
                assert row["net"] == row["improved"] == net and row["worsened"] == 0
                assert sum(row[k] for k in ("verified", "declined", "rejected", "skip")) == 288
            if name == "faults":
                for metric in ("net_per_usd", "net_per_minute"):
                    assert (rows["complement"][metric] > rows["skill"][metric]) == (order == "same")
                    if order == "same":
                        assert rows["cheapest"][metric] > rows["complement"][metric]


def test_route_and_position_diagnostics():
    from calibration.hermes_desk.p017.diagnostics import inspect

    panel = inspect(desk.replay()["faults"]["cases"])
    assert sum(row["both_delivered"] for row in panel["positions"].values()) == 61
    assert all(row["same_record"] == 0 for row in panel["positions"].values())
    routes = panel["routes"]["same"]
    assert (routes["complement_quoted_cents"], routes["skill_quoted_cents"]) == (7555, 7125)
    assert routes["rerouted"] == routes["skill_rejected"] == routes["complement_declined"] == 32
    assert panel["routes"]["reversed"]["loss"] == 12


def test_invalid_or_incomplete_replays(tmp_path):
    rows = (desk.HERE / "calls.jsonl").read_text().splitlines()
    path = tmp_path / "trial"
    for key, value in (("seat", "other"), ("input", ""), ("ms", -1), ("answer", "BUY")):
        path.write_text(json.dumps({**json.loads(rows[0]), key: value}))
        with pytest.raises(ValueError):
            desk.replay(path)
    for changed in (rows[:-1], rows + rows[:1], rows[:96] + ["{}"] + rows[97:]):
        path.write_text("\n".join(changed))
        with pytest.raises(ValueError):
            desk.replay(path)


def test_view_embeds_actual_display_pairs_and_scores():
    from calibration.hermes_desk.p017.view import build

    html = build()
    assert "/* DATA */" not in html and "/* STARS */" not in html
    data, _ = json.JSONDecoder().raw_decode(html.split("const data=", 1)[1])
    assert data["faults"]["scores"] == desk.replay()["faults"]["scores"]
    for case in data["faults"]["cases"]:
        if case["venue"]:
            first, second = case["layouts"]
            assert first == second[::-1]
