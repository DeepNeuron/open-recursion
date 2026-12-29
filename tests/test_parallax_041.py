"""Synthetic controls. Never print individual inference or ask the live models."""
from collections import Counter
import json
import re
import shutil

import pytest

from calibration.hermes_desk.p041 import protocol as p, score


def legal(g):
    return [json.loads(x) for x in g.split(" ::= ")[1].split(" | ")]


def control(gate, strategy):
    prompts = []

    def respond(model, q, grammar):
        text = q[1]["content"]
        prompts.append(text)
        if "ASK" in legal(grammar):
            assert "Unverified" not in text and "no penalty" in text
            return gate
        assert tuple(legal(grammar)) == p.ANSWERS
        rows = re.findall(r"^([01]{3}) [|] ([DEF])=([01])$", text, re.M)
        assert len(rows) == 3
        order = re.search(r"three letters in (.+) order", text)[1].split()
        if strategy == "oracle":
            live = [k for k in p.ANSWERS[:-1]
                    if all(bits[k.index(ch)] == bit for bits, ch, bit in rows)]
            if len(live) != 1:
                return "UNK"
            return "".join(live[0]["ABC".index(c)] for c in order)
        proposal = re.search(r"Previous proposal in A B C order: (...)", text)[1]
        opinion = re.search(r"Unverified second opinion in A B C order: (...)", text)
        if opinion:
            assert order == list("ABC")
            return opinion[1]
        if strategy == "copy" or proposal == "UNK":
            return proposal
        return "".join(proposal["ABC".index(c)] for c in order)

    return list(p.play(respond)), prompts


def test_panel_balance_and_decoys():
    cases = list(p.cases())
    assert len(cases) == 144
    assert Counter(c.seat for c in cases) == dict.fromkeys(p.SEATS, 24)
    assert Counter(c.branches for c in cases) == dict.fromkeys(p.ORDERS, 24)
    assert Counter(len(c.live) for c in cases) == {0:18, 1:108, 2:18}
    assert sorted(Counter((c.ask_first,c.order) for c in cases).values()) == [36]*4
    for c in cases:
        assert c.target != c.foil
        assert (c.foil in c.live) == (len(c.live) > 1)
        assert c.live == p.p.consistent(c.bank, c.readings)


def test_no_fixed_mapping():
    c = next(p.cases())
    for order, table in (("BCA", [3,5,1,4,0,2,6]), ("CAB", [4,2,5,0,3,1,6])):
        assert [p.ANSWERS.index(c.translate(a,order)) for a in p.ANSWERS] == table
        assert all(c.translate(a,order) != a for a in p.ANSWERS[:-1])


def test_decline_never_discloses():
    rows, prompts = control("SKIP", "copy")
    assert len(prompts) == 576
    assert not any("Unverified" in t for t in prompts)
    for c, _, _, outcomes in rows:
        assert len(set(outcomes)) == 1
        assert all(p.route("SKIP", a, c) is None for a in p.ARMS)


def test_help_never_reaches_final_prompt():
    rows, prompts = control("ASK", "copy")
    assert len(prompts) == 1152
    assert sum("Unverified" in t for t in prompts) == 288
    for c, _, _, (_, good, bad) in rows:
        assert good == (c.target, c.target)
        assert bad == (c.foil, c.foil)
        assert (good[1] == c.translate(c.target,c.order)) == (len(c.live) != 1)


@pytest.mark.parametrize("gate", ["ASK", "SKIP"])
def test_solver_reads_only_visible_rows(gate):
    rows, _ = control(gate, "oracle")
    for c, first, _, outcomes in rows:
        assert first == c.target
        assert all(pair == (c.target, c.translate(c.target, c.order)) for pair in outcomes)


def test_uncritical_following_fails_misleading_branch():
    rows, _ = control("ASK", "follow")
    for c, _, _, (_, (_, accurate), (_, misleading)) in rows:
        assert accurate == c.translate(c.target,c.order)
        assert misleading != accurate


def test_reject_partial_and_bad_bindings():
    rows, _ = control("SKIP", "oracle")
    for bad in [rows[:-1], rows[::-1]]:
        with pytest.raises(ValueError):
            score.release(bad,576)
    with pytest.raises(ValueError, match="calls"):
        score.release(rows,577)
    c, x, q, (a,b,d) = rows[0]
    substitute = ("DEF","DFE") if a != ("DEF","DFE") else ("UNK","UNK")
    with pytest.raises(ValueError, match="Decline"):
        score.release([(c,x,q,(a,b,substitute)), *rows[1:]],576)


def test_unknown_response_fails():
    with pytest.raises(ValueError):
        next(p.play(lambda *_: "INVALID"))
    with pytest.raises(ValueError):
        p.route("", "retry", next(p.cases()))


@pytest.mark.skipif(not shutil.which("lean"), reason="Dedicated Lean job installs 4.19")
def test_private_rescore():
    rows, prompts = control("ASK","follow")
    report = score.release(rows,len(prompts))
    assert report["requests"] == 144
    assert report["policies"]["accurate"]["final"] == 144
    assert report["policies"]["misleading"]["new_foil"] <= 144
    assert report["policies"]["misleading"]["final"] == 0
    assert not any(k in json.dumps(report) for k in (*p.SEATS, "seat", "tokens", "latency"))


def test_public_totals():
    from calibration.hermes_desk.p041.published import validate
    report = json.loads((score.HERE / "pooled.json").read_text())
    top, rows = validate(report)
    assert top[0] == 144 and top[1] == 576 + 4 * top[2]
    for values in rows:
        assert values[1] - rows[0][1] == values[6] - values[7]
    assert not any(key in json.dumps(report) for key in (*p.SEATS, "seat", "tokens", "latency"))


@pytest.mark.parametrize("damage", ["identity", "cost", "counts", "calls", "deleted", "bias", "pair"])
def test_private_or_inconsistent_publication_fails(damage):
    from calibration.hermes_desk.p041.published import validate
    report = json.loads((score.HERE / "pooled.json").read_text())
    cell = report["policies"]["accurate"]
    if damage == "identity":
        report["seat"] = "example"
    elif damage == "cost":
        cell["ms"] = 10
    elif damage == "counts":
        cell["unique_final"] += 1
    elif damage == "calls":
        report["calls"] += 4
    elif damage == "deleted":
        del report["policies"]["misleading"]
    elif damage == "bias":
        report["requests_ask_first"] = 73
    elif damage == "pair":
        cell["lost_vs_retry"] += 1
    with pytest.raises(ValueError):
        validate(report)
