"""Controls use scripted completions and never download models."""
from collections import Counter
from dataclasses import replace
import json
import random
import re
import shutil

import pytest

from calibration.hermes_desk.p044 import protocol as p, score


def scripted(seed=44):
    rng = random.Random(seed)

    def respond(model, messages, grammar):
        options = [json.loads(x) for x in grammar.split(" ::= ")[1].split(" | ")]
        return rng.choice(options), 80
    return p.play(respond)


def test_matched_panel():
    cases = list(p.panel.cases())
    assert Counter(p.assignment(c) for c in cases) == {
        (m, label): 18 for m in p.MASSES for label in p.LABELS}
    assert len(set((c.seat, c.bank, p.assignment(c)) for c in cases)) == 72
    assert sum(p.panel.targets(c)[3] != "WAIT" for c in cases) == 54
    assert all(5 not in a for a in p.ARMS.values())


def test_controls_and_call_costs():
    from test_parallax_043 import visible_solver

    def oracle(model, messages, grammar):
        q = messages[1]["content"]
        if "Prior weights" not in q:
            return visible_solver(model, messages, grammar), 10
        a, x, b = re.search(r"Prior weights (.)=(\d+), (.)=1", q).groups()
        ev = re.search(r"Under .: (\d+) in", q)
        return (b if ev and int(ev[1]) > int(x) else a), 10

    rows = p.play(oracle)
    report = score.pool(rows, 54*20 + 18*18)
    assert report["tokens"] == report["calls"]*10
    for arm, r in report["repairs"].items():
        assert r["correct"] == r["clean_suffix"] == 54
        assert r["gained"] == r["lost"] == 0
        assert r["wait_correct"] == 18
        assert r["checks"] == len(p.ARMS[arm])*54
        assert r["logical_tokens"] == 10*(324-r["checks"])
    for mass, group in report["evidence"].items():
        for v in group.values():
            assert v["eligible"] == v["strong_only"] == v["aligned"] == 36
            assert v["disagreements"] == v["rare"] == 0
            assert v["from_three" if mass == "2" else "from_five"] == 36


def test_repair_is_substitution():
    rows = scripted()
    for r in rows:
        gold = p.panel.targets(r.case)
        for k, indices in p.ARMS.items():
            path = r.paths[k][0]
            base = r.paths["natural"][0]
            if indices and all(j >= len(base) or base[j] == gold[j] for j in indices):
                assert path == base
            if k == "route_and_set" and gold[3] != "WAIT":
                assert path[3:5] == gold[3:5]
    report = score.pool(rows, sum(r.calls for r in rows))
    base = report["repairs"]["natural"]["correct"]
    for r in report["repairs"].values():
        assert r["correct"] == base + r["gained"] - r["lost"]
        assert r["clean_gains"] <= r["gained"]
    for group in report["evidence"].values():
        for v in group.values():
            assert sum(v[k] for k in score.EVIDENCE[-5:]) == v["eligible"]


def test_wrong_prior_and_reversal():
    row = scripted()[0]
    _, old = p.assignment(row.case)
    new = "A" if old == "B" else "B"
    r = replace(row, belief=(new,)*14)
    assert not any(score.evidence(r, 0))
    r = replace(row, belief=(old, old, new, old, new) + (old,)*9)
    v = dict(zip(score.EVIDENCE, score.evidence(r, 0), strict=True))
    assert v["reversals"] == v["from_five"] == 1


def test_reject_bad_data():
    rows = scripted()
    calls = sum(r.calls for r in rows)
    for data, n in [(rows[:-1], calls), (rows[::-1], calls), (rows, calls+1)]:
        with pytest.raises(ValueError):
            score.pool(data, n)
    for answer in [("bad", 1), ("00", 0), ("00", True)]:
        with pytest.raises(ValueError):
            p.run(rows[0].case, lambda *args: answer)


@pytest.mark.skipif(not shutil.which("lean"), reason="Dedicated proof job installs Lean")
def test_private_rescore():
    rows = scripted()
    report = score.release(rows, sum(r.calls for r in rows))
    assert not any(x in json.dumps(report) for x in (*p.panel.SEATS, "seat", "messages", "belief"))


def test_publication():
    from calibration.hermes_desk.p044.published import validate
    public = json.loads((score.HERE/"pooled.json").read_text())
    paths, curves = validate(public)
    assert len(paths) == len(curves) == 6
    assert not any(x in json.dumps(public) for x in (*p.panel.SEATS, "seat", "messages", "belief"))


@pytest.mark.parametrize("field", ["cost", "profile", "prior", "dose", "curve", "threshold",
                                   "pair", "count", "bool"])
def test_reject_publication(field):
    from calibration.hermes_desk.p044.published import validate
    data = json.loads((score.HERE/"pooled.json").read_text())
    v = data["evidence"]["4"]["transfer"]
    if field == "cost":
        data["repairs"]["values"]["fees"] = 170
    elif field == "profile":
        v["per_role"] = []
    elif field == "prior":
        v["eligible"] = 37
    elif field == "dose":
        v["disagreements"] += 1
    elif field == "curve":
        v["strong_only"] += 1
    elif field == "threshold":
        v["from_one"] += 1
    elif field == "pair":
        data["repairs"]["values"]["lost"] += 1
    elif field == "count":
        data["calls"] = 0
    else:
        v["rare"] = True
    with pytest.raises(ValueError):
        validate(data)
