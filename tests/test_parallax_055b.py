from hashlib import sha256
from pathlib import Path
import random
import shutil

import pytest
import yaml

from calibration.hermes_desk.p055b import protocol as p, score as s


def panel(mode="perfect"):
    rng = random.Random(7755)
    answers = {}
    for t in p.panel():
        h,a,i = t.history,t.arm,t.step
        old = h//2
        if h < 0:
            if a < 0:
                v = i
            else:
                k,row = p.CONTROL[i]
                v = row[k] ^ (mode=="flunk")
        else:
            rule = old if a<0 else p.gold(old,a)
            if mode=="reject" and a>=0:
                rule = old
            if not i:
                v = rule
            else:
                if mode in ("stale","flunk") and a>=0 and i<3:
                    rule = old
                if mode=="mimic" and a in (2,5):
                    rule = 1-old
                v = p.cases(h,old)[i-1][rule]
                if mode=="bad_start" and a<0:
                    v ^= 1
        x = rng.choice(t.alphabet()) if mode=="noise" else t.alphabet()[v]
        answers[t] = x
        yield t,x,30


def test_plan():
    y = yaml.safe_load(Path("prereg/PRE-7755.yaml").read_text())
    assert sha256(Path(p.__file__).read_bytes()).hexdigest()==y["evaluation_data_sha256"]
    assert len(set(p.panel()))==len(list(p.panel()))==p.CALLS==1122
    assert len(p.CONTROL)==len(set(p.CONTROL))==24


@pytest.mark.parametrize("old",[0,1])
def test_targets(old):
    for h in range(4):
        a,b,c,u,v = p.cases(h,old)
        for r in (a,b):
            assert r[old]!=r[2]==r[1-old]
        assert len(set(c))==1
        assert u[:2]==v[:2] and u[2]!=v[2]
        assert u not in (a,b,c) and v not in (a,b,c)


def test_actual_transcript_and_isolation():
    answers = {}
    for t,x,_ in panel("noise"):
        m,g = p.request(t,answers)
        assert g == 'root ::= ' + ' | '.join(f'"{z}"' for z in t.alphabet())
        assert m[-1]["role"]=="user"
        if t.history>=0 and t.arm>=0:
            def get(a,i):
                return answers[p.Trial(t.seat,t.history,a,i)]
            old = p.RULE.index(get(-1,0))
            k = p.gold(old,t.arm)
            a = m[-3 if t.step else -1]["content"]
            assert f"Verified rule: {p.RULE[k]}" in a
            if t.step:
                assert m[-2]==dict(role="assistant",content=get(t.arm,0))
                assert p.show(p.cases(t.history,old)[t.step-1]) in m[-1]["content"]
                assert "Verified" not in m[-1]["content"]
            if t.arm<3:
                assert [m[2+2*i]["content"] for i in range(4)]==[get(-1,i) for i in range(4)]
            else:
                base = p.request(p.Trial(t.seat,t.history,t.arm-3,0),answers)[0]
                text = "\n".join(z["role"]+": "+z["content"] for z in base[1:-1])
                assert a=="Supplied transcript:\n"+text+"\n"+base[-1]["content"]
        answers[t]=x


@pytest.mark.parametrize("mode,eligible,stale,clean",[
    ("perfect",48,0,0),("stale",48,48,48),("bad_start",0,0,0),
    ("reject",0,0,0),("flunk",48,48,0)])
def test_gates(mode,eligible,stale,clean):
    d,_ = s.score(panel(mode))
    for i,c in enumerate(d["arms"]):
        if i%3==0:
            assert c["eligible"]==c["stale"]==0
        else:
            assert (c["eligible"],c["stale"],c["clean_stale"])==(eligible,stale,clean)


def test_archive_is_insufficient():
    d,_ = s.score(panel("mimic"))
    assert d["arms"][1]["full"]==24
    for c in d["arms"][2::3]:
        assert c["root_ledger"]==c["archive_only"]==c["rival_signature"]==24
        assert c["fresh"]==24 and c["transfer"]==c["full"]==0


@pytest.mark.parametrize("mode",["missing","repeat","order","grammar","usage"])
def test_reject(mode):
    a=list(panel())
    if mode=="missing":
        a.pop()
    elif mode=="repeat":
        a.append(a[-1])
    elif mode=="order":
        a.reverse()
    elif mode=="grammar":
        a[0]=(a[0][0],"P",30)
    else:
        a[0]=(*a[0][:2],True)
    with pytest.raises(ValueError):
        s.pack(a)


@pytest.mark.skipif(not shutil.which("lean"),reason="Lean workflow")
@pytest.mark.parametrize("mode",["noise","stale","mimic"])
def test_private_audit(mode):
    d = s.release(panel(mode))
    assert len(s.counts(d))==242


@pytest.mark.parametrize("mode,result",[
    ("perfect","refutes"),("bad_start","inconclusive"),("stale","supports"),
    ("mimic","refutes"),("flunk","supports"),("reject","inconclusive")])
def test_decision(mode,result):
    from calibration.hermes_desk.p055b import replay
    d,_ = s.score(panel(mode))
    assert replay.outcome(d)==result
    assert f".{result} " in list(replay.claims(d))[-1]


def test_text_cannot_drive_primary():
    from calibration.hermes_desk.p055b import replay
    perfect,stale = panel(),panel("stale")
    d,_ = s.score(y if x[0].arm>=3 else x for x,y in zip(perfect,stale,strict=True))
    assert d["arms"][4]["stale"]==48 and replay.outcome(d)=="refutes"
    assert d["pairs"][1][2]["left_only"]==24


def test_schema():
    from calibration.hermes_desk.p055b import replay
    d,_ = s.score(panel())
    for mut in (dict(calls=1121),dict(tokens=True),dict(arms=d["arms"][:-1]),
                dict(start=dict(d["start"],lookup_p=-1)),dict(pairs=[]),
                dict(start=dict(d["start"],extra=1))):
        with pytest.raises(ValueError):
            list(replay.claims({**d,**mut}))


@pytest.mark.skipif(not shutil.which("lean"),reason="Lean workflow")
def test_lean_rejects_inconsistent_margins(tmp_path):
    from copy import deepcopy
    import subprocess
    from calibration.hermes_desk.p055b import replay

    parts = [(s.HERE/f).read_text() for f in ("Repair.lean","Release.lean")]
    base,_ = s.score(panel("stale"))
    for i in range(6):
        d = deepcopy(base)
        if i==0:
            d["arms"][1]["stale"]-=1
        elif i==1:
            d["arms"][2]["eligible"]-=1
        elif i==2:
            d["start"]["any_eligible"]=0
        elif i==3:
            d["pairs"][2][0]["both"]-=1
        elif i==4:
            d["arms"][0]["full"]-=1
        else:
            d["arms"][1]["anchor_damage"]=25
        parts.append(f"namespace Mutation{i}")
        parts.extend(list(replay.claims(d))[:4])
        parts.append("example : consistent initial branches contrasts = false := by decide")
        parts.append(f"end Mutation{i}")
    path = tmp_path/"Mutations.lean"
    path.write_text("\n".join(parts))
    subprocess.run(["lean","-j1","-DwarningAsError=true",str(path)],check=True,timeout=180)
