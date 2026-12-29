"""Synthetic controls exercise the instrument and information boundary without models."""
from collections import Counter
from dataclasses import replace
from itertools import product
import json
import random
import shutil

import pytest

from calibration.hermes_desk.p042 import protocol as p, score


def choices(grammar):
    return tuple(json.loads(t) for t in grammar.split(" ::= ")[1].split(" | "))


def simulate(seed=42):
    rng = random.Random(seed)
    calls = []
    def reply(m,q,g):
        calls.append(q)
        return rng.choice(choices(g))
    return list(p.play(reply)),len(calls)


def test_balance_and_disjoint():
    assert len(tuple(p.schedule())) == 6
    for s,_ in p.schedule():
        train, test = list(p.practice(s)),list(p.evaluation(s))
        assert len(train)==8 and len(test)==24
        assert {c.marks for c in train} == {"".join(x) for x in product("MN",repeat=3)}
        assert {c.bank for c in test} == set(p.BANKS)
        assert not {c.prices for c in train} & {c.prices for c in test}
        assert Counter(c.direct for c in test)=={"?":18,"0":3,"1":3}
        codes = {c.marks:c.working for c in train}
        assert all(codes[c.marks]==c.working for c in test)


def test_independent_probes_and_blind_histories():
    for s,_ in p.schedule():
        for c in p.evaluation(s):
            for a,ok in zip(p.SOURCES,c.working,strict=True):
                signals = {p.observation(c,a,w) for w in c.worlds}
                assert len(signals)==1+int(ok and c.state is None)
            if c.state is None:
                assert score.value(c,"0","SELF")==score.value(c,"1","SELF")==-2
                assert all(score.value(c,"0",a)==6-c.price(a) if ok
                           else score.value(c,"0",a)==-c.price(a)
                           for a,ok in zip(p.SOURCES,c.working,strict=True))


def test_no_truth_leak():
    s,m = next(p.schedule())
    c = next(p.evaluation(s))
    prompts = []
    def reply(_,q,g):
        prompts.append((q,g))
        return "WAIT"
    for actual in [c,replace(c,working=tuple(1-v for v in c.working))]:
        p.decide(reply,m,s,actual,"1")
    assert prompts[0] == prompts[1]
    with pytest.raises(ValueError):
        p.decide(lambda *_:"ASK",m,s,c,"0",arm="noask")


def test_feedback_isolation():
    s,_ = next(p.schedule())
    hist = [(c,"0","RIGHT") for c in p.practice(s)]
    tables = [p.memory(hist,a) for a in p.ARMS]
    assert tables[1]==tables[3]
    for lines in zip(*(t[3:] for t in tables),strict=True):
        assert len({r[:-3] for r in lines})==1
        assert lines[0].endswith("---")
        assert set(zip(lines[1][-3:],lines[2][-3:])) <= {("0","1"),("1","0")}


def test_simple_learner_transfers_with_fee_switch():
    # Learn a per-column symbol table only from the eight practice audits.
    n = 0
    for s,_ in p.schedule():
        code = {(j,c.marks[j]):ok for c in p.practice(s) for j,ok in enumerate(c.working)}
        for c in p.evaluation(s):
            if c.state is not None:
                continue
            menu = [(c.price(a),a) for j,a in enumerate(p.SOURCES) if code[j,c.marks[j]]]
            chosen = min(menu)[1] if menu else "WAIT"
            assert score.value(c,"0",chosen)==max(score.value(c,"0",a) for a in p.ACTIONS)
            n += 1
    assert n==108


def test_nonintervention_never_calls_sources():
    def reply(m,q,g):
        return "0" if choices(g)==("0","1") else "WAIT"
    rows=list(p.play(reply))
    score.check(rows,816)
    assert score.switches(rows)==[0]*4
    fixed=[sum(x) for x in zip(*map(score.vector,rows),strict=True)]
    assert fixed[:5]==[-288,252,144,144,0]
    assert fixed[6:19]==[0,0,0,18,0,0,0,0,144,0,0,288,0]


def test_same_reading_never_gets_another_answer():
    s,m = next(p.schedule())
    blind = [c for c in p.evaluation(s) if c.state is None]
    for c in blind:
        for act in p.SOURCES:
            qs=[]
            def respond(_,q,g):
                qs.append(q)
                return "UNK"
            p.follow(respond,m,s,c,"0",act)
            assert len(qs)==1+c.working[p.SOURCES.index(act)]
            assert all("audit" not in q[1]["content"] for q in qs)


def test_fail_closed():
    rows,n = simulate()
    for bad in (rows[:-1],rows[::-1]):
        with pytest.raises(ValueError):
            score.release(bad,n)
    with pytest.raises(ValueError,match="accounting"):
        score.release(rows,n+1)
    s,c,g,arms=rows[0]
    with pytest.raises(ValueError):
        score.check([(s,c,g,(*arms[:3],("ASK",("0","0")))),*rows[1:]],n)
    with pytest.raises(ValueError):
        next(p.play(lambda *_:"bad"))


def test_realized_never_exceeds_routing():
    rows,calls=simulate()
    score.check(rows,calls)
    for row in rows:
        values=score.vector(row)
        for i in range(6,len(values),13):
            assert values[i+1]<=values[i]<=values[5]


@pytest.mark.skipif(not shutil.which("lean"),reason="Dedicated proof job installs Lean")
def test_private_lean_rescore():
    result=score.release(*simulate())
    assert not any(x in json.dumps(result) for x in (*p.SEATS,"seat","tokens","latency"))
    assert result["policies"]["noask"]["ask"]==0


def test_pooled_results():
    from calibration.hermes_desk.p042.published import validate
    result=json.loads((score.HERE/"pooled.json").read_text())
    totals,rows=validate(result)
    assert len(rows)==4 and totals[0]==144
    assert all(row[0]>=row[1] for row in rows)
    assert not any(s in json.dumps(result) for s in (*p.SEATS,"seat","tokens","latency"))


@pytest.mark.parametrize("fault",["subject","time","extra","calls","score","routes","fee","mass","fixed"])
def test_corrupt_publication_rejected(fault):
    from calibration.hermes_desk.p042.published import validate
    result=json.loads((score.HERE/"pooled.json").read_text())
    cell=result["policies"]["feedback"]
    if fault=="subject":
        result["person"]="x"
    elif fault=="time":
        cell["ms"]=120
    elif fault=="extra":
        result["policies"]["group"]=cell
    elif fault=="calls":
        result["calls"]=0
    elif fault=="score":
        cell["realized"]+=1
    elif fault=="routes":
        cell["ask"]+=1
    elif fault=="fee":
        cell["fees"]+=1
    elif fault=="mass":
        cell["wrong_half"]+=1
    elif fault=="fixed":
        result["fixed"]["SELF"]+=16
    with pytest.raises(ValueError):
        validate(result)
