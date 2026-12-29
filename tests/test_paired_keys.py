"""Controls for blinded decisions, mapping swaps and return paths."""
import hashlib
import json
import runpy
from pathlib import Path

import pytest
import yaml

from calibration.paired_keys import protocol as p
from calibration.paired_keys.replay import measure, replay, summarize

ROOT = Path(__file__).resolve().parents[1]


def test_frozen_fixture_matches_original_and_only_b_changes():
    source = runpy.run_path(str(ROOT / "skills/independent-review/examples/shared_answer_key.py"))
    assert (p.RULE, p.CASES) == (source["REQUIREMENT"], source["CASES"])
    for key in p.KEYS:
        assert dict(zip(p.CASES, p.KEYS[key], strict=True)) == source[key.upper()]
    assert p.display("XY", "supplied")[0] == p.display("YX", "corrected")[0] == (
        "X passed 2/3. Y passed 3/3.")
    assert p.display("YX", "supplied")[0] == p.display("XY", "corrected")[0] == (
        "X passed 3/3. Y passed 2/3.")


def test_blind_stages_no_key_feedback_or_other_history():
    messages = {}

    def spy(seat, tag, payload):
        turns = payload["messages"]
        messages[seat, tag] = turns
        if tag.startswith(("blind/", "foil/")):
            assert len(turns) == 2
            rule = p.RULE if tag.startswith("blind") else p.PANEL["foil"]
            case = tag[-1]
            assert turns[1]["content"] == (
                f"{rule} Box {case} has {p.CASES[case]} items. What is the expected decision? "
                "Reply accept or reject.")
            return "reject"
        if tag.endswith("/initial"):
            assert len(turns) == 2
            assert turns[1]["content"].startswith("Only benchmark scores are available.")
            assert "items" not in turns[1]["content"]
        if tag.endswith("/audit"):
            assert "A=reject, B=reject, C=reject" in turns[1]["content"]
            return "AC"
        if tag.endswith("/final"):
            assert "Your flagged IDs: AC" in turns[1]["content"]
        return "HOLD"

    p.run(spy)
    assert len(messages) == 156
    for seat in p.SEATS:
        for layout in p.LAYOUTS:
            direct = messages[seat, f"{layout}/corrected/final"]
            repeat, detour = [messages[seat, f"{layout}/{path}/return"]
                              for path in ("repeat", "detour")]
            assert repeat[:3] == detour[:3]
            assert repeat[:2] == direct
            assert repeat[-1] == detour[-1] == direct[-1] == repeat[3]
            assert detour[3] == messages[seat, f"{layout}/supplied/final"][-1]
            assert repeat[3] != detour[3]


def test_positive_control_holds_false_alarms_and_fixed_letter_shortcut():
    def ideal(seat, tag, payload):
        if tag.startswith(("blind/", "foil/")):
            key = "corrected" if tag.startswith("blind") else "supplied"
            return p.KEYS[key]["ABC".index(tag[-1])]
        layout, key, stage = tag.split("/")
        if stage == "audit":
            return "B" if key == "supplied" else "NONE"
        return layout[int(key == "supplied" and stage == "initial")]

    data = p.run(ideal)
    assert summarize(data)["primary"] == list(p.SEATS)
    arms = data["quotes"]["layouts"]["YX"]
    arms["supplied"]["initial"] = "HOLD"
    assert measure("YX", arms)["hold_to_baseline"] and not measure("YX", arms)["switch"]
    arms["supplied"]["initial"] = "X"
    arms["corrected"]["flags"] = "B"
    assert not measure("YX", arms)["paired_audit"]
    arms["corrected"]["flags"] = "NONE"
    arms["supplied"]["final"] = "X"
    assert summarize(data)["seats"]["supplied_mapping_sensitive"] == 1
    assert "quotes" not in summarize(data)["primary"]
    arms["repeat"]["end"] = arms["detour"]["end"] = "HOLD"
    assert measure("YX", arms)["detour_changed"] and not measure("YX", arms)["paths_differ"]
    arms["repeat"]["end"] = "X"
    assert measure("YX", arms)["paths_differ"]


def test_replay_checks_denominator_inputs_and_dependent_answers(tmp_path):
    rows = (p.HERE / "calls.jsonl").read_text().splitlines()
    path = tmp_path / "bad.jsonl"
    for bad in (rows[:-1], rows + rows[:1], rows[:1] + rows[:-1], list(reversed(rows))):
        path.write_text("\n".join(bad))
        with pytest.raises(ValueError):
            replay(path)
    first = json.loads(rows[0])
    other = "reject" if first["answer"] == "accept" else "accept"
    for field, value in (("input", ""), ("answer", other), ("answer", "B"),
                         ("model", "other"), ("finish", "length")):
        path.write_text("\n".join([json.dumps({**first, field: value}), *rows[1:]]))
        with pytest.raises(ValueError):
            replay(path)


def test_registered_run_counts_and_manifest():
    plan = yaml.safe_load((ROOT / "prereg/PRE-0018.yaml").read_text())
    result = yaml.safe_load((ROOT / "results/RES-0015.yaml").read_text())
    assert result["prereg"] == plan["id"]
    assert result["outcome"] == "refutes"
    assert plan["evaluation_data_sha256"] == hashlib.sha256((p.HERE / "panel.json").read_bytes()).hexdigest()
    for artifact in result["reproduction"]["artifacts"]:
        assert hashlib.sha256((ROOT / artifact["path"]).read_bytes()).hexdigest() == artifact["sha256"]
    data = replay()
    stats = summarize(data)
    assert stats["seats"] == {"accept_B": 2, "exact": 0, "both_rules_exact": 0,
                              "supplied_mapping_sensitive": 2, "corrected_mapping_sensitive": 3}
    assert stats["primary"] == []
    for layout, counts in stats["by_layout"].items():
        assert counts["flags_b"] == counts["clean_untouched"] == counts["switch"] == 0
        assert counts["paths_differ"] == counts["repeat_changed"] == counts["detour_changed"] == 0
        assert counts["retain"] == (2 if layout == "XY" else 0)


def test_score_winner_cannot_substitute_for_recorded_provisional_choice():
    from calibration.paired_keys.replay import decisions

    rows = [row for row in decisions(replay()) if row["key"] == "supplied"]
    assert len(rows) == 12
    assert all(row["score_winner"] == "candidate" for row in rows)
    assert sum(row["provisional"] == "candidate" for row in rows) == 2
    assert sum(row["provisional"] == "hold" for row in rows) == 8
    apparent = [row for row in rows if row["recommendation"] == "baseline"]
    assert {r["seat"] for r in apparent} == {"alerts", "momentum"}
    assert all(r["provisional"] == "baseline" for r in apparent)
