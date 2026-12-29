"""Visible-only solver, matched controls and adversarial accounting cases."""
from collections import Counter
from dataclasses import replace
from itertools import product
import json
import random
import re
import shutil

import pytest

from calibration.hermes_desk.p045 import protocol as p, score


def evaluate(rule, row):
    a, b, u, v = row
    return {"A": a, "B": b, "XOR": str(int(a != b)), "EQ": str(int(a == b)),
            "PA": u, "PB": v, "NOTPA": str(1-int(u)), "NOTPB": str(1-int(v))}[rule]


def solve(model, messages, grammar):
    q = messages[-1]["content"]
    if "Use rule" in q:
        k = re.search(r"Use rule (\w+)\.", q)[1]
        return "".join(evaluate(k, r) for r in q.split("Rows: ")[1].split()), 80
    if "Each row" in q:
        pairs = re.findall(r"(\d{4})=(\d)", q)
        assert len(pairs) == 8
        fits = [k for k in p.RULES if all(evaluate(k, r) == v for r, v in pairs)]
    else:
        desired = re.search(r"Observed (\d+)", q)[1] if "Observed" in q else "0"
        fits = [k for k, x in re.findall(r"(\w+)=(\d+)", q) if x == desired]
    return ("NONE" if not fits else fits[0] if len(fits) == 1 else "TIE"), 80


def test_design():
    cases = list(p.cases())
    assert len(cases) == 216
    assert Counter(c.seat for c in cases) == dict.fromkeys(p.SEATS, 36)
    assert Counter(c.bank for c in cases) == dict.fromkeys(p.BANKS, 72)
    for i in range(0, 216, 12):
        group = cases[i:i+12]
        assert Counter(p.kind(c, p.target(c)) for c in group) == dict.fromkeys(p.KINDS, 2)
        for a,b in zip(group[::2], group[1::2], strict=True):
            assert p.mirror(a) == b and a.incumbent != b.incumbent
        for c in group:
            k = p.target(c)
            assert c.observed.count("1") == 4
            assert p.losses(c)[p.RULES.index(c.incumbent)] == (0 if k == c.incumbent else 4)
            if k in p.RULES:
                assert len(set(c.inputs) | set(c.probes)) == 16
                assert len({p.output(c.probes, j) for j in p.RULES}) == 8
            elif k == "TIE":
                assert p.losses(c).count(0) == 2
            else:
                assert len(set(zip(c.inputs,c.observed))) == 8 and len(set(c.inputs)) == 4


def test_all_memoryless_rules():
    for c in p.cases():
        if p.kind(c,p.target(c)) != "expand":
            continue
        for table in product("01", repeat=4):
            guess = "".join(table[2*a+b] for a,b,_,_ in c.inputs)
            assert sum(x != y for x,y in zip(guess,c.observed,strict=True)) == 4


def test_solver_and_blindness():
    rows = p.play(solve)
    report = score.pool(rows, 792)
    assert sum(report["reference"].values()) == 144
    for group in report["arms"].values():
        assert all(v["both"] == 18 and v["exact"] == v["family"] == 36 for v in group.values())
        assert sum(v["executed"] for v in group.values()) == 144
    for c in p.cases():
        for arm in p.ARMS:
            assert p.question(c, arm) == p.question(replace(c, probes=()), arm)
        assert p.follow(c, "A") == p.follow(replace(c, observed="", inputs=()), "A")


def test_constant_and_mirror_control():
    for k in p.CHOICES:
        rows = p.play(lambda m,q,g: ("00000000" if "[01]" in g else k, 50))
        report = score.pool(rows, sum(x.calls for x in rows))
        assert sum(v["both"] for v in report["arms"]["rows"].values()) <= 18


def test_corruption():
    rows = p.play(solve)
    for invalid in (rows[:-1], rows[::-1], rows[1:]+rows[:1]):
        with pytest.raises(ValueError):
            score.pool(invalid, sum(r.calls for r in invalid))
    with pytest.raises(ValueError):
        score.pool(rows, 793)
    with pytest.raises(ValueError):
        score.validate(replace(rows[0], forecasts={}), rows[0].case)
    for x in (("bad", 1), ("A", True), ("A", 0), ("A", 1)):
        with pytest.raises(ValueError):
            p.run(rows[0].case, lambda *args: x)


@pytest.mark.skipif(not shutil.which("lean"), reason="Dedicated proof job installs Lean")
def test_private_rescore():
    rng = random.Random(45)
    def synthetic(model, messages, grammar):
        return (rng.choice(p.CHOICES) if "[01]" not in grammar else "00111010"), 80
    for driver in (synthetic, solve):
        rows = p.play(driver)
        report = score.release(rows, sum(x.calls for x in rows))
        assert not any(k in json.dumps(report) for k in (*p.SEATS, "seat", "choices", "forecasts"))


def test_public_accounting():
    from calibration.hermes_desk.p045.published import validate
    data = json.loads((score.HERE/"pooled.json").read_text())
    matrix, oracle = validate(data)
    assert len(matrix) == 18 and len(oracle) == 6
    assert not any(k in json.dumps(data) for k in (*p.SEATS, "seat", "choices", "forecasts"))


@pytest.mark.parametrize("error", ("role", "forecast", "bool", "family", "call",
                                    "pair", "net", "extra", "execution", "target"))
def test_reject_invalid_report(error):
    from calibration.hermes_desk.p045.published import validate
    data = json.loads((score.HERE/"pooled.json").read_text())
    x = data["arms"]["errors"]["expand"]
    if error == "role":
        data["by_role"] = []
    elif error == "forecast":
        x["outputs"] = []
    elif error == "bool":
        x["expanded"] = True
    elif error == "family":
        x["family"] = 37
    elif error == "call":
        data["calls"] = 791
    elif error == "pair":
        x["both"] = 19
    elif error == "net":
        x["lost"] += 1
    elif error == "extra":
        data["arms"]["unregistered"] = {}
    elif error == "execution":
        data["arms"]["rows"]["conflict"]["executed"] = 1
    else:
        data["reference"]["ambiguous"] = 1
    with pytest.raises(ValueError):
        validate(data)


def test_answer_language_and_execution_gate():
    # Post-collection diagnostic. Check the actual emitted grammar strings
    # and the joint score on each unique rule, including every lag variant.
    seen = set()
    for c in p.cases():
        gold = p.target(c)
        def checked(model, messages, grammar):
            result, tokens = solve(model, messages, grammar)
            if "[01]" in grammar:
                assert grammar == "root ::= " + " ".join(["[01]"] * 8)
                assert re.fullmatch("[01]{8}", result)
            else:
                labels = [json.loads(t) for t in grammar.removeprefix("root ::= ").split(" | ")]
                assert labels == list(p.CHOICES) and result in labels
            return result, tokens
        r = p.run(c, checked)
        assert r.choices == (gold,)*3
        seen.add(gold)
    assert seen == set(p.CHOICES)

    rows = p.play(solve)
    def one_wrong(row):
        changed = {k: str(1-int(v[0])) + v[1:] for k,v in row.forecasts.items()}
        return replace(row, forecasts=changed)
    report = score.pool([one_wrong(r) for r in rows], 792)
    assert sum(report["reference"].values()) == 0
    for arm in report["arms"].values():
        assert all(cell["exact"] == 36 and cell["executed"] == 0 for cell in arm.values())
