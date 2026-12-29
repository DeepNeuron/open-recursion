"""Offline regression checks for the frozen receipt and lineage experiment."""
import json
from pathlib import Path

import pytest
import yaml

from calibration.hermes_desk import benchmark as original
from calibration.hermes_desk.p014 import benchmark as desk
from calibration.hermes_desk.p014.collect import act

ROOT = Path(__file__).resolve().parents[1]
LOG = desk.HERE / "votes.jsonl"


def test_matched_interventions_and_hidden_twins():
    plan = yaml.safe_load((ROOT / "prereg/PRE-0011.yaml").read_text())
    assert desk.digest(desk.PANEL.read_bytes()) == plan["evaluation_data_sha256"]
    assert [c[:3] for c in desk.CASES] == original.CASES
    for case in desk.CASES:
        normal, routes = desk.render(case, "original")
        faulty, other = desk.render(case, "faults")
        assert routes == other
        assert {j for j in range(6) if normal[j] != faulty[j]} == set(case[-2:])
        assert [faulty[j].receipt for j in case[-2:]] == ["cached", "withdrawn"]
    for i in (18, 20, 22):
        first, second = desk.CASES[i:i+2]
        for condition in ("original", "faults"):
            assert desk.render(first, condition) == desk.render(second, condition)
        assert (sum(x >= 300 for x in first[2]) >= 3) != (sum(x >= 300 for x in second[2]) >= 3)


def test_exact_threshold():
    opening = 10**20
    boundary = 103 * opening // 100
    assert desk.qualifies(desk.Feed(opening, boundary, "direct"))
    assert not desk.qualifies(desk.Feed(opening, boundary-1, "direct"))
    for bad in (0, -1, 3.0, True):
        with pytest.raises(ValueError):
            desk.qualifies(desk.Feed(bad, 10000, "direct"))


def test_only_seat_and_receipt_reach_inference():
    class Spy:
        seat, model = "quotes", "qwen"

        def __init__(self):
            self.seen = []

        def choose(self, messages, actions):
            self.seen.append(messages)
            return actions[len(self.seen)-1], type("Usage", (), dict(prompt_tokens=10, completion_tokens=1))

    a, b = Spy(), Spy()
    one = act(a, desk.Feed(10000, 10300, "delayed"))
    two = act(b, desk.Feed(10000, 9000, "delayed"))
    assert one["input"] != two["input"]
    assert a.seen == b.seen == desk.prompts(a.seat, "delayed")
    assert "10300" not in str(a.seen)
    assert "A = yes" in str(a.seen[0]) and "B = yes" in str(a.seen[1])
    assert desk.judgment(one["answers"]) == "use"
    assert desk.judgment("BA") == "exclude"
    assert desk.judgment("AA") == desk.judgment("BB") == "unstable"
    with pytest.raises(ValueError):
        desk.judgment("A")


def test_masking_and_contradiction_at_one_origin():
    up = desk.Feed(10000, 10300, "direct")
    down = desk.Feed(10000, 10299, "delayed")
    keep = ["use"] * 6
    assert desk.decisions([up]*6, keep, "abcdef")["parallax"]
    assert not desk.decisions([up]*6, keep, "aaabbb")["parallax"]
    feeds = [up, down, up, up, down, down]
    assert not desk.decisions(feeds, keep, "aabcde")["parallax"]
    keep[1] = "unstable"
    result = desk.decisions(feeds, keep, "aabcde")
    assert result["parallax"] and not result["majority"] and not result["trace"]
    with pytest.raises(ValueError):
        desk.decisions(feeds, keep, "aabc?e")


def test_cached_and_withdrawn_do_not_confirm_metadata():
    up = desk.Feed(10000, 10400, "direct")
    faulty = [desk.Feed(10000, 10400, k) for k in ("cached", "withdrawn")]
    feeds = [up, up, *faulty] + [desk.Feed(10000, 10100, "direct")]*2
    result = desk.decisions(feeds, ["use"]*6, desk.PORTS)
    assert result["majority"] and result["parallax"] and not result["metadata"]


def test_recorded_scores_and_integrity():
    result = yaml.safe_load((ROOT / "results/RES-0008.yaml").read_text())
    for artifact in result["reproduction"]["artifacts"]:
        assert desk.digest((ROOT / artifact["path"]).read_bytes()) == artifact["sha256"]
    saved = desk.replay()
    primary = saved["panels"]["faults_disclosed"]
    assert primary["parallax_vs"]["majority"] == dict(wins=9, losses=12, ties=3)
    assert primary["scores"]["metadata"] == dict(correct=17, false_buy=0, missed_buy=7)
    assert saved["panels"]["faults_masked"]["scores"]["metadata"]["false_buy"] == 4
    assert saved["panels"]["original_disclosed"]["scores"]["trace"]["correct"] == 21
    assert sum(j["valid_unstable"] + j["invalid_unstable"] for j in saved["judgments"].values()) == 235
    for panel in saved["panels"].values():
        for score in panel["scores"].values():
            assert sum(score.values()) == 24


@pytest.mark.parametrize("field", ["case", "masked", "disclosed", "seat", "model", "input", "answers", "ms", "missing"])
def test_reject_broken_replay(tmp_path, field):
    rows = [json.loads(line) for line in LOG.read_text().splitlines()]
    if field == "missing":
        rows.pop()
    elif field in ("case", "masked", "disclosed"):
        rows[0][field] = "aaaaaa"
    else:
        rows[0]["agents"][0][field] = "?"
    path = tmp_path / "bad.jsonl"
    path.write_text("\n".join(map(json.dumps, rows)))
    with pytest.raises(ValueError):
        desk.replay(path)


def test_view_has_replay_and_stars():
    from calibration.hermes_desk.p014.view import build

    html = build(LOG)
    assert "/* DATA */null" not in html and "/* STARS */" not in html
    assert "faults_masked" in html and "hidden-6" in html
