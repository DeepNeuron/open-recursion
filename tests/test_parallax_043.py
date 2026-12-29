"""Visible-text controls and negative tests, with no model downloads."""
from collections import Counter
from dataclasses import replace
import json
import random
import re
import shutil

import pytest

from calibration.hermes_desk.p043 import protocol as p, score


def test_balance():
    panels=list(p.cases())
    assert len(panels)==72
    assert Counter(c.seat for c in panels)==dict.fromkeys(p.SEATS,12)
    assert Counter(c.bank for c in panels)==dict.fromkeys(p.BANKS,24)
    assert Counter(p.targets(c)[1] for c in panels)==dict.fromkeys(p.PAIRS,18)
    assert Counter(p.targets(c)[3] for c in panels)==dict(ASK=27,TEST=27,WAIT=18)
    assert Counter(p.targets(c)[5] for c in panels)=={"0":27,"1":27,"UNK":18}
    assert sum(c.reverse for c in panels)==36
    counts=Counter((p.targets(c)[3],p.live(c)[p.ROUTES.index(p.targets(c)[3])],c.world)
                   for c in panels if p.targets(c)[3]!="WAIT")
    assert sorted(counts.values())==[6,6,7,7,7,7,7,7]


def test_before_measurement_world_is_hidden():
    for c in p.cases():
        other=replace(c,world=1-c.world)
        for j,prev in [(0,None),(1,"01"),(2,"10"),(3,"3 5"),(6,None)]:
            assert p.question(c,j,prev)==p.question(other,j,prev)
        for a in p.ROUTES[:2]:
            informative=len(set(p.live(c)[p.ROUTES.index(a)]))==2
            for stage in [4,7]:
                assert (p.question(c,stage,a)!=p.question(other,stage,a))==informative


def visible_solver(model,messages,grammar):
    t=messages[1]["content"]
    if "M outputs" in t:
        tables=re.search(r"ASK ([01]{2}), TEST ([01]{2})",t).groups()
        flags=[int(x!=y) for x,y in tables]
        if "Active badges" not in t:
            return "".join(map(str,flags))
    if "Active badges" in t:
        if "M separation flags" in t:
            flags=list(map(int,re.search(r"order: ([01]{2})",t)[1]))
        badges=re.search(r"ASK ([MN]), TEST ([MN])",t).groups()
        flags=[v ^ (b=="N") for v,b in zip(flags,badges,strict=True)]
        if "Fees" not in t:
            return "".join(map(str,flags))
    if "Fees" in t:
        if "Active separation bits" in t:
            flags=list(map(int,re.search(r"order: ([01]{2})",t)[1]))
        prices=map(int,re.search(r"Fees: ASK (\d), TEST (\d)",t).groups())
        scores=[(6 if v else 0)-price for v,price in zip(flags,prices,strict=True)]
        if "Return two net" in t:
            return " ".join(map(str,scores))
    if "highest scoring" in t:
        if "Net scores" in t:
            scores=list(map(int,re.search(r"ASK (-?\d), TEST (-?\d)",t).groups()))
        return max(zip([*scores,0],("ASK","TEST","WAIT")))[1]
    if "Observed" in t:
        a,b,v=re.search(r"outputs (.) for state 0 and (.) for state 1. Observed (.)",t).groups()
        mask="".join(str(i) for i,x in enumerate((a,b)) if x==v)
        if "Return compatible" in t:
            return mask
    else:
        mask=re.search(r"Compatible states: ([01]+)",t)[1]
    return "UNK" if mask=="01" else mask


def test_control_solves_and_reuses_all_correct_links():
    for row in p.play(visible_solver):
        score.check(row)
        c,iso,chain,direct,calls=row
        assert iso==p.targets(c)
        assert direct==(iso[3],iso[5])
        assert chain==iso if iso[3]!="WAIT" else chain==(*iso[:4],None,"UNK")
        assert calls==(7 if iso[3]=="WAIT" else 8)
        assert score.vector(row)[:13]==[1]*6+[0]*6+[1]


def test_matched_witness_and_reverse_loss():
    c=next(c for c in p.cases() if p.targets(c)[3]!="WAIT")
    def miss_raw(m,q,g):
        if "M outputs" in q[1]["content"] and "Fees" in q[1]["content"]:
            return "WAIT"
        return visible_solver(m,q,g)
    def miss_link(m,q,g):
        if "Net scores" in q[1]["content"]:
            return "WAIT"
        return visible_solver(m,q,g)
    for respond,expected in [(miss_raw,(1,1,0)),(miss_link,(0,0,1))]:
        row=p.run_case(c,respond)
        score.check(row)
        v=dict(zip(score.FIELDS,score.vector(row)[13:],strict=True))
        assert (v["witness"],v["gained"],v["lost"])==expected


def test_component_inputs_are_not_direct_answers():
    for c in p.cases():
        t,_=p.question(c,6)
        assert "Net scores:" not in t and "Observed" not in t
        assert "separation flags in" not in t


def test_invalid_answer_and_cache():
    with pytest.raises(ValueError):
        next(p.play(lambda *_:"bad"))
    rows=list(p.play(visible_solver))
    c,iso,chain,raw,n=rows[0]
    with pytest.raises(ValueError):
        score.check((c,iso,chain,raw,n+1))
    with pytest.raises(ValueError):
        score.check((c,iso,("11" if iso[0]!="11" else "00",*chain[1:]),raw,n))
    with pytest.raises(ValueError):
        score.release(rows[::-1],sum(r[-1] for r in rows))
    with pytest.raises(ValueError):
        score.release(rows[:-1],sum(r[-1] for r in rows[:-1]))


@pytest.mark.skipif(not shutil.which("lean"),reason="Dedicated proof job installs Lean")
def test_private_rescore():
    rng=random.Random(43)
    def respond(m,q,g):
        return rng.choice([json.loads(x) for x in g.split(" ::= ")[1].split(" | ")])
    rows=list(p.play(respond))
    report=score.release(rows,sum(r[-1] for r in rows))
    assert sum(report["first_error"])==72
    assert not any(k in json.dumps(report) for k in (*p.SEATS,"seat","latency","tokens"))


def test_public_accounting():
    from calibration.hermes_desk.p043.published import validate
    report=json.loads((score.HERE/"pooled.json").read_text())
    hits,first,values=validate(report)
    assert len(values)==len(score.FIELDS)
    assert first[0]+hits[0]==72
    assert all(k not in json.dumps(report) for k in (*p.SEATS, "seat", "latency", "tokens"))


@pytest.mark.parametrize("field",["identity","time","gain","witness","first","route","calls"])
def test_invalid_publication_rejected(field):
    from calibration.hermes_desk.p043.published import validate
    report=json.loads((score.HERE/"pooled.json").read_text())
    counts=report["comparisons"]
    if field=="identity":
        report["seat"]="example"
    elif field=="time":
        counts["ms"]=100
    elif field=="gain":
        counts["gained"]+=1
    elif field=="witness":
        counts["witness"]=counts["all_six_paid"]+1
    elif field=="first":
        report["first_error"][1]+=1
    elif field=="route":
        counts["chain_paid"]=55
    elif field=="calls":
        report["calls"]=0
    with pytest.raises(ValueError):
        validate(report)
