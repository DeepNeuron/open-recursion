"""Replay PRE-0009 from immutable ballots without installing the inference stack."""
import json
from pathlib import Path

import pytest
import yaml

from calibration.hermes_desk import benchmark as desk

ROOT = Path(__file__).resolve().parents[1]
LOG = desk.HERE / "votes.jsonl"


def test_frozen_balanced_panel_and_hidden_twins():
    plan = yaml.safe_load((ROOT / "prereg/PRE-0009.yaml").read_text())
    assert desk.digest(desk.PANEL.read_bytes()) == plan["evaluation_data_sha256"]
    assert len({case for case, _, _ in desk.CASES}) == len(desk.CASES) == 24
    assert all(len(venues) == len(tape) == 6 for _, venues, tape in desk.CASES)
    assert sum(sum(x >= 300 for x in t) >= 3 for _, _, t in desk.CASES) == 12
    for i in (18, 20, 22):
        (_, venues, first), (_, other, second) = desk.CASES[i:i+2]
        assert venues == other
        assert (sum(x >= 300 for x in first) >= 3) != (sum(x >= 300 for x in second) >= 3)
        for seat, venue in zip(desk.SEATS, venues):
            for tool in (None, *desk.TOOLS):
                assert desk.prompts(seat, desk.observation(first, venue), tool) == desk.prompts(
                    seat, desk.observation(second, venue), tool)


def test_ties_and_shared_feeds():
    buy, wait = desk.VOTES
    assert desk.decisions([buy]*6, "aaabbb") == dict(
        majority=True, parallax=False, raw_three=True, roots_four=False)
    assert desk.decisions([buy]*3 + [wait]*3, "abcdef") == dict(
        majority=False, parallax=True, raw_three=True, roots_four=False)
    # Two tied venues cannot supply the third confirmation.
    assert not desk.decisions([buy, wait, buy, wait, buy, buy], "aabbcd")["parallax"]
    assert desk.decisions([buy, buy, wait, buy, buy, wait], "aaabcd")["parallax"]
    with pytest.raises(ValueError):
        desk.decisions([buy]*5, "abcde")
    with pytest.raises(ValueError):
        desk.decisions([buy]*6, "abcc?d")


def test_inputs_are_local_and_the_units_agree():
    assert desk.prompts("quotes", 0) == desk.prompts("quotes", 500)
    assert "3.01%" in desk.prompts("quotes", 301, "PERCENT")[-1]["content"]
    assert "301 basis points" in desk.prompts("quotes", 301, "BPS")[-1]["content"]
    assert "299 basis points" in desk.prompts("quotes", 299, "BPS")[-1]["content"]
    with pytest.raises(ValueError):
        desk.prompts("quotes", 450, "OTHER")


def test_manifest_and_saved_run():
    result = yaml.safe_load((ROOT / "results/RES-0006.yaml").read_text())
    for artifact in result["reproduction"]["artifacts"]:
        assert desk.digest((ROOT / artifact["path"]).read_bytes()) == artifact["sha256"]
    saved = desk.replay(LOG)
    assert len(saved["cases"]) == sum(saved["parallax_vs_majority"].values()) == 24
    for name, score in saved["scores"].items():
        assert sum(score.values()) == 24
        assert score["correct"] == sum(r[name] == r["key"] for r in saved["cases"])
    assert all(m["BUY"] + m["WAIT"] == 48 for m in saved["models"].values())
    assert all(r["numeric"] == r["key"] for r in saved["cases"][:18])
    assert saved["scores"]["numeric"]["correct"] == 21


@pytest.mark.parametrize("corruption", ["missing", "order", "seat", "model", "read", "vote", "input", "roots", "cost"])
def test_replay_rejects_broken_binding(tmp_path, corruption):
    rows = [json.loads(line) for line in LOG.read_text().splitlines()]
    first = rows[0]["agents"][0]
    if corruption == "missing":
        rows.pop()
    elif corruption == "order":
        rows[0], rows[1] = rows[1], rows[0]
    elif corruption == "roots":
        rows[0]["mcp_roots"] = "aaaaaa"
    elif corruption == "cost":
        first["ms"] = -1
    else:
        first[corruption] = "bogus"
    path = tmp_path / "partial.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    with pytest.raises(ValueError):
        desk.replay(path)


def test_diagnostic_preserves_original_prompts_and_changes_only_the_last_message():
    from calibration.hermes_desk import probe

    rows = list(probe.trials())
    assert len(rows) == 72
    for (base, a), (examples, b) in zip(rows[::2], rows[1::2]):
        assert base["seat"] == examples["seat"] and base["gain"] == examples["gain"]
        assert a[:-1] == b[:-1] and b[-1]["content"].endswith(a[-1]["content"])
    grades = probe.score(desk.HERE / "probe.jsonl")
    assert {k: sum(v["correct"] for v in seats.values()) for k, seats in grades.items()} == {
        "original": 18, "examples": 18}


def test_static_view_includes_all_recorded_cases():
    from calibration.hermes_desk.view import build

    html = build(LOG)
    assert "/* DATA */" not in html and "/* STARS */" not in html
    assert all(f'"case": "{case}"' in html for case, _, _ in desk.CASES)
