"""Adversarial controls for access without loss of the additional rules."""
import csv
from itertools import product
from math import comb

import pytest
import yaml

from calibration.hermes_desk.skill_access import protocol as p, score, verify


def test_frozen():
    pre = yaml.safe_load((p.HERE.parents[2]/"prereg/PRE-5825.yaml").read_text())
    assert p.panel_digest() == pre["evaluation_data_sha256"]
    assert len(set(p.screen())) == 768 and len(set(p.study(0))) == 320
    assert len(set(sum(p.SCREEN+p.TEST+p.POOL, ()))) == 144
    assert len(set(p.library())) == 32


def test_qualification():
    data = {c: p.gold(c) for c in p.screen()}
    assert p.admitted(data) == list(range(6))
    for f in (lambda c: 1, lambda c: c.key, lambda c: c.swap, lambda c: p.gold(c)^c.swap):
        assert not p.admitted({c:f(c) for c in p.screen()})
    for wins in [23,24]:
        flipped = {c:y ^ int(not c.swap and c.card>=wins) for c,y in data.items()}
        g = p.qualify(flipped, 0)
        assert g["numerator"] == sum(comb(32,k) for k in range(wins,33))
        assert g["admitted"] == (wins==24)


def test_selection():
    d = {c:p.gold(c) for c in p.study(0)}
    for j in range(14):
        d[p.Case(0,"acquire2",j,0,0,1)] ^= 1
    assert p.bundle(d,0) == [14,15] and not list(p.interventions(d,0))
    d[p.Case(0,"acquire2",3,0,0,1)] ^= 1
    assert p.bundle(d,0) == [3,14,15]
    assert len(set(p.interventions(d,0))) == 24*144


def test_keys():
    for pairs in ((("a","b"),("a","c")), (("b","c"),)):
        with pytest.raises(ValueError):
            p.select(pairs, "a")


@pytest.mark.parametrize("target", range(4))
def test_no_leakage_or_omission(target):
    d = {c:p.gold(c) for c in p.study(0)}
    library = {x:x for x in p.library()}
    picked = [1,4,9]
    for b,k in product(range(2),repeat=2):
        c = p.Case(0,"raw",8,target,b,k)
        def payload(stage, swap=b):
            return p.payload(c._replace(stage=stage,swap=swap),d,library,picked)
        src = p.Case(0, "base1" if target==0 else "acquire1",
                     8 if target==0 else picked[target-1], 0,b,k)
        assert payload("route")==p.payload(src,d,library,None)
        assert payload("wrong",0)==payload("wrong",1)
        assert payload("raw")==payload("repeat")
        for arm in p.ARMS:
            msgs = payload(arm)["messages"]
            text = "\n".join(m["content"] for m in msgs)
            if arm!="wrong":
                assert payload(arm,0)!=payload(arm,1)
            if arm in ("route","wrong","reverse"):
                assert text.count("Key: ")==1
            else:
                assert text.count("Key: ")==4+int(arm in ("focus","echo"))
                for t,j in enumerate(picked,1):
                    left = b*int(t==target)
                    body = p.file(j,(left,1-left))
                    assert (body.splitlines()[-1] if arm=="compact" else body) in text
        a = payload("route")["messages"][1]["content"].split(".\n")[0]
        z = payload("reverse")["messages"][1]["content"].split(".\n")[0]
        assert a[5:].split(", ")==z[5:].split(", ")[::-1]


def test_recovery_is_joint_and_repeatable():
    # 0 is old-only. 1 passes eight canonical probes. 2 is unstable at raw.
    # 3 is a strict witness. 4 is harmed. 5 is recovered only by routing.
    x = {k:{0:0,1:0,2:0,3:0,4:65535,5:0} for k in p.ARMS}
    x["repeat"][2]=15
    x["focus"]={0:15,1:0x3333,2:65535,3:65535,4:0,5:0}
    x["route"][5]=65535
    r = score.analyze(x)
    assert r["eligible"]==[0,1,3,5] and r["inconsistent"]==[2]
    f = r["arms"]["focus"]
    assert f["rescued_no_new"]==[0]
    assert f["rescued_canonical"]==[1,3] and f["rescued_joint"]==[3]
    assert f["harmed"]==[4] and score.verdict({"a":r})=="supports"
    x["focus"][3]=65534
    assert score.verdict({"a":score.analyze(x)})=="refutes"
    assert score.verdict({})=="inconclusive"
    del x["route"][1]
    with pytest.raises(ValueError):
        score.analyze(x)


def fixture():
    rows = [p.HEADER]
    data = {}
    library = {x:x for x in p.library()}
    for c in p.panel(data):
        y = p.gold(c)
        if c.seat != 0:
            y = 1
        elif c.stage == "base2" and c.card >= 2:
            y = 0
        elif c.stage in ("raw","repeat") and c.target == 0:
            y = 1
        key = p.digest(p.payload(c,data,library,[0,1,2]))
        rows.append([*c,y,99,2,key])
        data[c]=y
    return rows


def read(path, rows):
    with path.open("w",newline="") as f:
        csv.writer(f,lineterminator="\n").writerows(rows)
    return score.load(path)


def test_end_to_end(tmp_path):
    r = score.score(*read(tmp_path/"trial.csv",fixture()))
    assert r["calls"]==768+320+2*144 and r["verdict"]=="supports"
    assert r["roles"]["quotes"]["arms"]["focus"]["rescued_joint"]==[0,1]
    lines = list(verify.lines(r))
    verify.compare(r, lines)
    lines[-1]="witnesses 0"
    with pytest.raises(ValueError):
        verify.compare(r,lines)


@pytest.mark.parametrize("fault",["extra","missing","order","gate","label","token","hash","select"])
def test_reject(tmp_path,fault):
    rows = fixture()
    if fault=="extra":
        rows.append(rows[-1])
    elif fault=="missing":
        rows.pop()
    elif fault=="order":
        rows[-2],rows[-3]=rows[-3],rows[-2]
    elif fault=="gate":
        for row in rows[1:769]:
            row[6]=1
    elif fault=="label":
        rows[-1][6]=2
    elif fault=="token":
        rows[-1][8]=17
    elif fault=="hash":
        rows[-1][-1]="0"*64
    else:
        next(r for r in rows if r[1]=="acquire2" and r[2]==1)[6] ^= 1
    with pytest.raises(ValueError):
        read(tmp_path/"bad.csv",rows)


def test_repeated_rule_is_not_a_new_skill(tmp_path):
    r = score.score(*read(tmp_path/"trial.csv",fixture()))
    focus = r["eligible_totals"]["focus"]
    assert focus["blocks"] == focus["joint"] == 2
    assert focus["hits"] == 32
    assert focus["distinct_pool_indices"] == {
        i:dict(exposures=2, perfect=2) for i in range(3)}
