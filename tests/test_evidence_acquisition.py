"""No model calls or credentials needed."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "calibration" / "evidence_acquisition"


@pytest.fixture(scope="module")
def pilot():
    # Other pilots have their own modules called report and benchmark.
    modules = ("benchmark", "collect", "report")
    previous = {k: sys.modules.pop(k) for k in modules if k in sys.modules}
    sys.path.insert(0, str(PILOT))
    try:
        import benchmark
        import collect
        import report
        yield benchmark, collect, report
    finally:
        sys.path.remove(str(PILOT))
        for k in modules:
            sys.modules.pop(k, None)
        sys.modules.update(previous)


def test_registration_and_roster(pilot):
    b, _, _ = pilot
    reg = yaml.safe_load((ROOT / "prereg" / "PRE-0004.yaml").read_text(encoding="utf8"))
    assert reg["evaluation_data_sha256"] == hashlib.sha256((PILOT / "cases.json").read_bytes()).hexdigest()
    slots = b.schedule()
    assert len(slots) == len(set(slots)) == 32
    for model in b.MODELS:
        first = [a for m, _, a in slots[::2] if m == model]
        assert first.count("skills") == first.count("baseline") == 4
    for a, other in zip(slots[::2], slots[1::2]):
        assert a[:2] == other[:2]
        assert set((a[2], other[2])) == set(b.ARMS)


def test_packets_isolate_offers_and_keys(pilot):
    b, _, _ = pilot
    case = dict(b.CASES["quota"], key="HIDDEN", sufficient=[["SECRET"]])
    for arm in b.ARMS:
        first = b.packet(case, arm)
        second = b.packet(case, arm, ["a"])
        for text in (first, second):
            assert "HIDDEN" not in text and "SECRET" not in text
            for guide in b.GUIDES:
                body = (ROOT / "skills" / guide / "SKILL.md").read_text(encoding="utf8")
                assert (body in text) == (arm == "skills")
        for key, offer in case["offers"].items():
            assert offer[3] not in first
            assert (offer[3] in second) == (key == "a")


def test_guess_wrong_answer_and_alternative_paths(pilot):
    b, _, _ = pilot
    case = b.CASES["carry"]
    assert b.score(case, ["b"], "B")["quality"] == 0
    assert b.score(case, ["a", "b"], "A")["quality"] == 0
    for route in (["a", "b"], ["b", "a"], ["d"]):
        assert b.score(case, route, "B")["quality"] == 1
    assert b.score(b.CASES["receipt"], [], "C")["quality"] == 1


@pytest.mark.parametrize("buy", [["a", "a"], ["x"], "a", [False], [None], ["a", "d"]])
def test_bad_request_stops_before_reveal(pilot, buy):
    b, c, r = pilot
    slot = (b.MODELS[0], "carry", "baseline")
    row = c.trial(slot, lambda *_: (usage(), {"buy": buy}))
    assert row["status"] == ("over_budget" if buy == ["a", "d"] else "malformed")
    assert len(row["calls"]) == 1
    assert r.check(row, slot)["quality"] == 0


def usage():
    return dict(input_tokens=10, cached_input_tokens=5, output_tokens=3, ms=5)


def test_failure_after_purchase_keeps_both_costs(pilot):
    b, c, r = pilot
    slot = (b.MODELS[1], "warehouse", "skills")
    calls = iter([(usage(), {"buy": ["a", "c"]}), ({"ms": 180000}, "timeout")])
    row = c.trial(slot, lambda *_: next(calls))
    result = r.check(row, slot)
    assert (result["usd"], result["minutes"], result["quality"]) == (4, 3, 0)


def test_aggregate_ratios_and_pairing(pilot):
    b, c, r = pilot
    data = []
    for slot in b.schedule():
        _, name, arm = slot
        case = b.CASES[name]
        acquired = case["sufficient"][-1] if arm == "skills" else []
        replies = iter([{"buy": acquired}, {"answer": case["key"]}])
        data.append(c.trial(slot, lambda *_: (usage(), next(replies))))
    result = r.evaluate(data)
    assert result["outcome"] == "inconclusive"
    pooled = result["pooled"]
    assert pooled["baseline"]["per_usd"] is None
    assert pooled["baseline"]["correct"] == 16
    assert pooled["paired"] == {"wins": 12, "losses": 0, "ties": 4}
    assert pooled["skills"]["per_usd"] == round(16 / pooled["skills"]["usd"], 6)
    assert pooled["skills"]["per_minutes"] == round(16 / pooled["skills"]["minutes"], 6)
    for invalid in (data[:-1], data + data[:1], data[::-1], [data[1], *data[1:]]):
        with pytest.raises(ValueError):
            r.evaluate(invalid)


def test_joint_decision_rule(pilot):
    _, _, r = pilot
    base = dict(supported=10, usd=20, minutes=20, status={"ok": 16})
    assert r.classify(base, base) == "inconclusive"
    assert r.classify(base, dict(base, minutes=19)) == "inconclusive"
    assert r.classify(base, dict(base, usd=19, minutes=19)) == "supports"
    assert r.classify(base, dict(base, usd=19, minutes=21)) == "refutes"
    assert r.classify(base, dict(base, supported=9, usd=10, minutes=10)) == "refutes"
    assert r.classify(base, dict(base, status={"transport": 1})) == "failed-execution"


def test_collector_requires_explicit_live_flag(tmp_path):
    out = tmp_path / "ledger"
    proc = subprocess.run([sys.executable, PILOT / "collect.py", out], capture_output=True)
    assert proc.returncode == 2 and not out.exists()


def test_duplicate_fields_and_invalid_telemetry(pilot):
    b, c, r = pilot
    with pytest.raises(ValueError):
        json.loads('{"buy":["a"],"buy":[]}', object_pairs_hook=c.strict_object)
    slot = b.schedule()[0]
    row = c.trial(slot, lambda *_: (usage(), "malformed"))
    row["calls"][0]["cached_input_tokens"] = 15
    with pytest.raises(ValueError):
        r.check(row, slot)


def test_followup_is_separate_and_frozen(pilot):
    b, _, r = pilot
    reg = yaml.safe_load((ROOT / "prereg" / "PRE-0005.yaml").read_text(encoding="utf8"))
    digest = hashlib.sha256((PILOT / "stress.json").read_bytes()).hexdigest()
    assert reg["evaluation_data_sha256"] == digest
    assert set(b.CASES).isdisjoint(b.STRESS)
    assert len(set(b.schedule(b.STRESS))) == 16
    with pytest.raises(ValueError):
        r.evaluate(r.load(PILOT / "trials.jsonl"), b.STRESS)


def test_arithmetic_keys(pilot):
    b, _, _ = pilot
    # Integer arithmetic on the planned denominators, without rounding.
    assert 64 * 100 < 48 * 135 <= 65 * 100
    assert (68 + 11) * 100 < 64 * 125
    assert not any(100 * new == 122 * old
                   for old in range(76, 85) for new in range(91, 109))
    assert (17 - (8 + 4)) * 100 < 5 * 120
    for name, key in (("integer", "B"), ("rework", "B")):
        assert b.score(b.STRESS[name], [], key)["quality"] == 1


def test_two_partial_receipts_are_required(pilot):
    b, _, _ = pilot
    case = b.STRESS["handoff"]
    for ids in (["c"], ["f"], ["c", "e"], ["a", "b", "c", "e"]):
        assert b.score(case, ids, "C")["quality"] == 0
    for ids in (["c", "f"], ["d"]):
        assert b.score(case, ids, "C")["quality"] == 1


def test_first_run_report_replays(pilot):
    b, _, r = pilot
    result = r.evaluate(r.load(PILOT / "trials.jsonl"))
    assert result["outcome"] == "inconclusive"
    assert result["pooled"]["paired"] == {"wins": 0, "ties": 16, "losses": 0}
    for arm in b.ARMS:
        totals = result["pooled"][arm]
        assert (totals["supported"], totals["usd"], totals["minutes"]) == (16, 44, 40)


def test_followup_report_replays(pilot):
    b, _, r = pilot
    result = r.evaluate(r.load(PILOT / "stress.jsonl"), b.STRESS)
    assert result["outcome"] == "inconclusive"
    assert result["pooled"]["paired"] == {"wins": 0, "ties": 8, "losses": 0}
    for arm in b.ARMS:
        totals = result["pooled"][arm]
        assert (totals["supported"], totals["usd"], totals["minutes"]) == (8, 20, 18)
