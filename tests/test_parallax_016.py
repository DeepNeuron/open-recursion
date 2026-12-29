"""Synthetic exchange and benchmark invariants, without inference dependencies."""
import json
from pathlib import Path

import pytest
import yaml

from calibration.hermes_desk.p014.benchmark import PANEL
from calibration.hermes_desk.p016 import benchmark as desk
from calibration.hermes_desk.p016 import market as m

ROOT = Path(__file__).resolve().parents[1]
PERFECT = m.profile([(True, 90)]*8)
ROSTER = {s: {d: PERFECT for d in m.DOMAINS} for s in m.OFFERS}


def order_and_reply():
    ledger = m.Ledger()
    fp = m.requirements("strict_ai", "timing")
    order = m.request("job", "a", "strict_ai", "quotes", fp)
    ledger.issue(order, ROSTER, set(m.OFFERS))
    reply = dict(id="job", venue="a", scope=m.SCOPE, choice="FIRST", confidence=70,
                 **{"from": "quotes"})
    return ledger, order, reply


def test_settlement_conserves_budget_and_rejects_replay():
    ledger, order, reply = order_and_reply()
    bill = ledger.settle(order, reply, {"quotes"})
    assert bill["credit"] == bill["debit"] == 45
    assert sum(ledger.credits.values()) + ledger.cents == 300
    assert ledger.seconds == 135
    with pytest.raises(ValueError):
        ledger.settle(order, reply, {"quotes"})
    with pytest.raises(ValueError):
        ledger.issue(order, ROSTER, {"quotes"})


@pytest.mark.parametrize("field", ["id", "venue", "from", "scope", "choice"])
def test_wrong_receipt_never_debits(field):
    ledger, order, reply = order_and_reply()
    reply[field] = "invalid"
    with pytest.raises(ValueError):
        ledger.settle(order, reply, {"quotes"})
    assert (ledger.cents, ledger.seconds) == m.LIMIT


def test_revocation_decline_and_changed_terms():
    ledger, order, reply = order_and_reply()
    with pytest.raises(ValueError):
        ledger.settle(order, reply, set())
    with pytest.raises(ValueError):
        ledger.settle({**order, "cents": 99}, reply, {"quotes"})
    order["desired"]["max_brier"] = 1
    with pytest.raises(ValueError):
        ledger.settle(order, reply, {"quotes"})
    order["desired"]["max_brier"] = .25
    reply["choice"] = "DECLINE"
    bill = ledger.settle(order, reply, {"quotes"})
    assert bill["debit"] == 0 and bill["balance"] == 300 and bill["seconds_left"] == 135


def test_match_is_local_scoped_and_budgeted():
    fp = m.requirements("strict_ai", "timing")
    assert m.match("strict_ai", fp, ROSTER, m.LIMIT, {"quotes"}) == "quotes"
    assert m.match("strict_ai", fp, ROSTER, m.LIMIT, {m.HUMAN}) is None
    assert m.match("mixed", fp, ROSTER, m.LIMIT, {m.HUMAN}) == m.HUMAN
    assert m.match("strict_ai", fp, ROSTER, (44, 180), set(m.OFFERS)) is None
    assert m.match("strict_ai", fp, ROSTER, (300, 24), set(m.OFFERS)) is None
    assert m.match("strict_ai", fp, {"quotes": {"cancellation": PERFECT}}, m.LIMIT, {"quotes"}) is None
    with pytest.raises(ValueError):
        m.match("strict_ai", m.requirements("cheapest", "timing"), ROSTER, m.LIMIT, {"quotes"})
    _, order, _ = order_and_reply()
    assert "profiles" not in order and "trials" not in order


def test_pressure_confidence_cannot_replace_calibration():
    fp = m.Fingerprint("timing")
    assert m.passes(PERFECT, fp)
    assert not m.passes(m.profile([(True, 90)]*7+[(False, 90)]), fp)
    assert not m.passes(m.profile([(True, 90)]*7+[(False, None)]), fp)
    missing = m.profile([(True, 90)]*4+[(False, None)]*4)
    assert missing.answered == 0 and not m.passes(missing, fp)
    assert m.profile([(True, 70)]*8).brier == .09


def test_no_charge_for_already_supported_or_no_candidate():
    def forbidden(*args):
        pytest.fail("Must not purchase")

    for state in (dict.fromkeys("abc", True), dict.fromkeys("abcd", False)):
        result = desk.exchange(desk.CASES[0], "faults", "mixed", state, ROSTER, forbidden)
        assert result["supported"] and result["cents"] == result["seconds"] == 0
    missing = desk.exchange(desk.CASES[0], "faults", "strict_ai", {}, {}, forbidden)
    assert not missing["supported"] and missing["cents"] == missing["seconds"] == 0


def test_no_disclosure_of_hidden_key_before_acquisition():
    plan = yaml.safe_load((ROOT / "prereg/PRE-0014.yaml").read_text())
    assert desk.digest(PANEL.read_bytes()) == plan["evaluation_data_sha256"]
    for i in (18, 20, 22):
        first, second = desk.CASES[i:i+2]
        assert desk.render(first, "faults") == desk.render(second, "faults")
        for v in "cdef":
            notes, choice, _, tag = desk.packet(first, v)
            other, k, _, t = desk.packet(second, v)
            assert (notes, choice, tag) == (other, k, t)
            p = desk.prompts("quotes", m.domain_for(v), notes, True)
            assert first[0] not in str(p) and "gain" not in str(p)


def test_wrong_record_consumes_budget_without_adding_support():
    case = desk.CASES[18]
    result = desk.exchange(case, "faults", "cheapest", {"a": True, "b": True}, ROSTER,
                           lambda token, *_: ("SECOND" if desk.packet(case, token[-1])[1] == "FIRST"
                                             else "FIRST") + " 70")
    assert result["cents"] == 180 and result["seconds"] == 180
    assert not result["supported"]
    assert all(e["result"] == "rejected" and e["gain_bp"] is None for e in result["events"])


def test_aggregate_rates_and_no_free_infinite_efficiency():
    base = dict(buy=False, supported=False, cents=0, seconds=0, events=[])
    success = dict(base, buy=True, supported=True, cents=100, seconds=30)
    fail = dict(base, cents=300, seconds=150)
    rows = [dict(key=True, arms={"none": base, "test": arm}) for arm in (success, fail)]
    assert desk.metrics(rows, "none")["correct_per_usd"] is None
    scores = desk.metrics(rows, "test")
    assert scores["new_support_per_usd"] == .25
    assert scores["net_correct_per_minute"] == 1/3


def test_published_manifest_scores_and_ledger():
    result = yaml.safe_load((ROOT / "results/RES-0011.yaml").read_text())
    for artifact in result["reproduction"]["artifacts"]:
        assert desk.digest((ROOT / artifact["path"]).read_bytes()) == artifact["sha256"]
    data = desk.replay()
    assert data["usage"]["calls"] == 249 and data["usage"]["audits"] == 48
    scores = data["faults"]["scores"]
    assert scores["ranked_ai"]["new_support_per_usd"] == 600/2050
    assert scores["cheapest"]["new_support_per_minute"] == 420/1980
    assert scores["ranked_ai"]["correct"] == scores["cheapest"]["correct"] == 21
    for name in ("original", "faults"):
        for row in data[name]["rows"]:
            for arm in row["arms"].values():
                receipts = [e for e in arm["events"] if "payment" in e]
                assert arm["cents"] == sum(e["payment"]["credit"] for e in receipts) <= m.LIMIT[0]
                assert arm["seconds"] == sum(e["request"]["seconds"] for e in receipts) <= m.LIMIT[1]
                assert all(e["request"]["id"] == e["reply"]["id"] == e["payment"]["id"] for e in receipts)
                if arm["supported"]:
                    assert row["key"] == arm["buy"]


@pytest.mark.parametrize("field", ["input", "seat", "model", "answer", "id", "ms", "extra", "missing", "roots"])
def test_replay_integrity(tmp_path, field):
    records = [json.loads(s) for s in (desk.HERE / "calls.jsonl").read_text().splitlines()]
    if field == "extra":
        records.append(False)
    elif field == "missing":
        records.pop()
    elif field == "roots":
        records[96]["roots"] = "aaaaaa"
    else:
        records[0][field] = "invalid"
    path = tmp_path / "broken.jsonl"
    path.write_text("\n".join(map(json.dumps, records)))
    with pytest.raises(ValueError):
        desk.replay(path)


def test_html_contains_scoped_example():
    from calibration.hermes_desk.p016.view import build

    page = build()
    assert "/* DESK */null" not in page and "/* STARS */" not in page
    assert "faults/hidden-3/mixed/c" in page and "faults/hidden-3/ranked_ai/c" in page
