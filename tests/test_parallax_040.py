"""Only public synthetic fixtures and local control policies."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from itertools import product
import re

import pytest

from calibration.hermes_desk.p040 import cost, history as h, probe
from calibration.hermes_desk.p040.review import Guide, SelfReview, Summary, group_guide


def test_suffix_is_censored_after_loss():
    for flags in product((True, False), repeat=3):
        expected = next((j + 1 for j in range(3) if all(flags[j:])), None)
        assert h.sustained(flags) == expected


def test_pinned_transcripts_fail_closed(monkeypatch):
    monkeypatch.setitem(h.PINS, "p039", "0" * 64)
    with pytest.raises(ValueError, match="mismatch"):
        list(h.leaves())


def test_paths_and_distinct_costs():
    assert h.timing_overlap() == dict(shared_roles=1, replies=[39, 69], median_ms=[190, 297])
    a, b, c = h.diagnose().values()
    assert (a["changed"], a["behavioral"], a["first_fix"]) == (10, 0, 0)
    assert (b["first_by_round"], b["suffix_by_round"]) == ([3, 0, 0], [0, 0, 1])
    assert (b["missed"], b["relapse"], b["censored"], b["complete"]) == (104, 3, 35, 0)
    assert (c["first_fix"], c["collateral"], c["complete"]) == (36, 47, 6)
    assert [x["median_ms"] for x in (a, b, c)] == [185.5, 214, 341]
    assert sum(e["cost"][0] < e["cost"][1] for e in h.events() if e["arm"] == "examples") == 3
    assert [(g["openings"], g["complete"]) for g in h.by_difficulty()
            if g["arm"] == "guarded"] == [(2, 2), (6, 1), (5, 0), (23, 3)]


def test_census():
    c = cost.census()
    assert (c["invalid"], c["preserve_premium"], c["full_premium"]) == (4302, 834, 3390)
    assert all(0 < a <= b <= f <= 6 and (a == b or (a,b) == (1,2))
               for a,b,f,n in c["histogram"])
    with pytest.raises(ValueError):
        cost.distance(0, "XXXXXX")


def test_one_decision_per_leaf():
    result = h.integration()
    assert result == dict(leaves=181, unique=146, correct=29, two_slots=74,
                          three_slots=43, ambiguous_conflict=28, median_ms=299)
    assert Counter(e["guide"] for e in h.leaves()) == {Guide.CHECK: 146, Guide.OPEN: 35}
    for method in [h.diagnose, h.integration]:
        with pytest.raises(ValueError):
            method("person")


def test_all_six_reconcile():
    repairs = [h.diagnose(s)["examples"] for s in h.SEATS]
    assert len(repairs) == 6 and all(r["paths"] == 6 for r in repairs)
    assert sum(r["missed"] for r in repairs) == 104
    assert sum(h.integration(s)["correct"] for s in h.SEATS) == 29


PURPOSE = {"purpose": "self-review"}


def test_consent_including_authority_and_scope(monkeypatch):
    monkeypatch.setattr(h, "diagnose", lambda _: {"examples": {
        "paths": 2, "missed": 2, "relapse": 0, "censored": 1, "median_ms": 10}})
    o, a, s = object(), object(), object()
    with pytest.raises(ValueError):
        SelfReview(h.SEATS[0], o, o, s)
    session = SelfReview(h.SEATS[0], o, a, s)
    assert session.read(o, s, **PURPOSE) is None
    assert not session.opt_in(o, a, s, **PURPOSE)
    assert not session.opt_in(o, a, s, **PURPOSE, consent=1)
    assert not session.opt_in(o, a, s, purpose="share", consent=True)
    for keys in ((a,a,s), (o,o,s), (o,a,o)):
        assert not session.opt_in(*keys, **PURPOSE, consent=True)
    assert session.opt_in(o,a,s, **PURPOSE, consent=True)
    assert session.read(o,s,purpose="share") is None
    assert session.read(a,s, **PURPOSE) is None
    assert session.read(o,o, **PURPOSE) is None
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(lambda _: session.read(o,s, **PURPOSE), range(3)))
    assert results.count(None) == 2
    assert next(r for r in results if r) == Summary(6, 2, 0, 1, 10)
    assert not session.opt_in(o,a,s, **PURPOSE, consent=True)


@pytest.mark.parametrize("end", ["owner", "authority", "expiry", "during", "late"])
def test_revocation_and_deadline(end, monkeypatch):
    o, a, s = object(), object(), object()
    now = [0]
    session = SelfReview(h.SEATS[0], o,a,s, clock=lambda: now[0])
    assert session.opt_in(o,a,s, **PURPOSE, consent=True)
    original = h.diagnose

    def run(seat):
        if end == "during":
            session.revoke(o)
        if end == "late":
            now[0] = 61
        return original(seat)

    monkeypatch.setattr(h, "diagnose", run)
    if end == "expiry":
        now[0] = 60
    if end in ("owner", "authority"):
        session.revoke(o if end == "owner" else a)
    assert session.read(o,s, **PURPOSE) is None
    assert session.read(o,s, **PURPOSE) is None


def test_public_evidence_only(monkeypatch):
    monkeypatch.setattr(h, "diagnose", lambda *args: pytest.fail("private lookup"))
    for _,bank,_,readings,kind,live in probe.cases():
        want = Guide.OPEN if kind == "open" else Guide.INVALID if not live else Guide.CHECK
        assert group_guide(bank, readings) == want
    for bad in [(("1",0), ("1",0)), (("1",False),), (("1",2),), (("10",1),), ("A",)]:
        with pytest.raises(ValueError):
            group_guide(0,bad)
    with pytest.raises(TypeError):
        group_guide(0, (), seat=h.SEATS[0])


def solve(messages):
    # Independent positive control reads just the displayed bit strings.
    rows = re.findall(r"^([01]{3}) [|] ([DEF])=([01])$", messages[-1]["content"], re.M)
    assert len(rows) == 3
    possible = [k for k in h.devices.KEYS
                if all(bits[k.index(ch)] == bit for bits,ch,bit in rows)]
    return possible[0] if len(possible) == 1 else "?"


def test_fresh_protocol_balanced_and_solvable():
    assert Counter(k for *_,k,_ in probe.cases()) == {
        "swap": 54, "cycle": 36, "open": 18, "inconsistent": 18, "confirm": 18}
    calls = []

    def oracle(s,m,q,g):
        calls.append(q)
        assert all(json.dumps(a) in g for a in probe.ANSWERS)
        return solve(q), 1, 2

    rows = list(probe.play(oracle))
    assert len(rows) == 288 and len(calls) == 720
    assert sum("satisfying" in q[-1]["content"] for q in calls) == 144
    assert all(x["steps"][0] == y["steps"][0] and x["arm"] != y["arm"]
               for x,y in zip(rows[::2],rows[1::2],strict=True))
    result = probe.summarize(rows)
    assert all(g["censored"] == 0 for g in result.values())
    assert not any(seat in json.dumps(result) for seat in h.SEATS)


def test_constant_and_abstain_controls():
    def copy(s,m,q,g):
        return re.search(r"Previous proposal: (...)",q[-1]["content"])[1], 0, 0
    hold = probe.summarize(probe.play(copy))
    abstain = probe.summarize(probe.play(lambda *_: ("?", 0, 0)))
    for arm in ("list", "repeat"):
        for kind in ("swap", "cycle", "confirm", "open", "inconsistent"):
            key = kind + "/" + arm
            assert (hold[key]["censored"] == 0) == (kind == "confirm")
            assert (abstain[key]["censored"] == 0) == (kind in ("open", "inconsistent"))
        assert hold["open/" + arm]["final_conflict"] == 0
    with pytest.raises(ValueError):
        next(probe.play(lambda *_: ("garbage",1,1)))


def test_release_refuses_incomplete_or_mixed_panels():
    from calibration.hermes_desk.p040.pool import certify
    rows = list(probe.play(lambda *_: ("?", 0, 1)))
    with pytest.raises(ValueError, match="Incomplete"):
        certify(rows[:-2])
    with pytest.raises(ValueError, match="Unpaired"):
        certify([rows[0], *rows[:-1]])
    with pytest.raises(ValueError, match="assignment"):
        certify(rows[48:] + rows[:48])


def test_group_page_contains_only_public_evidence():
    page = (h.HERE / "group.html").read_text()
    assert all(g.value in page for g in Guide)
    assert all(s.lower() not in page.lower() for s in h.SEATS)
    assert all(x not in page for x in ("__DATA__", "median_ms", "const data=", "tokens"))
    assert "default-src 'none'" in page and "fetch(" not in page


def test_published_budget_and_disclosure():
    from calibration.hermes_desk.p040 import published
    panel = json.loads((h.HERE / "pooled.json").read_text())
    cells = published.validate(panel)
    assert panel["calls"] == 720 and len(cells) == 10
    assert not any(seat in json.dumps(panel) for seat in h.SEATS)
    repeat, assisted, tokens = published.totals(cells)
    assert 0 <= repeat <= 90 and 0 <= assisted <= 90
    assert tokens == sum(sum(r["tokens"]) for r in cells.values()) - sum(
        r["tokens"][0] for k, r in cells.items() if k.endswith("/repeat"))


@pytest.mark.parametrize("damage", ["extra", "usage", "shared", "missing", "budget", "suffix"])
def test_invalid_aggregate_refused(damage):
    from calibration.hermes_desk.p040 import published
    panel = json.loads((h.HERE / "pooled.json").read_text())
    r = panel["conditions"]["cycle/list"]
    if damage == "extra":
        r["private"] = []
    elif damage == "usage":
        r["tokens"][2] = -1
    elif damage == "shared":
        r["median_ms"][0] += 1
    elif damage == "missing":
        del panel["conditions"]["confirm/repeat"]
    elif damage == "budget":
        panel["calls"] += 144
    elif damage == "suffix":
        r["suffix_start"][0] += 1
    with pytest.raises(ValueError):
        published.validate(panel)
