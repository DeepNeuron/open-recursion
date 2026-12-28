"""Synthetic answers only. Test blindness, matched inputs and failure handling."""
import csv
from itertools import product
import random

import pytest
import yaml

from calibration.hermes_desk.skill_access import protocol as iv
from calibration.hermes_desk.skill_provenance import protocol as p, score, verify


def test_frozen_panel():
    pre = yaml.safe_load((p.HERE.parents[2]/"prereg/PRE-5826.yaml").read_text())
    assert p.panel_digest()==pre["evaluation_data_sha256"]
    assert len(set(p.panel()))==p.CALLS==4608
    assert len(set(p.library()))==48
    terms = set(sum(p.TOPICS,()))
    assert len(terms)==48 and not terms.intersection(sum(iv.SCREEN+iv.TEST+iv.POOL,()))
    assert p.MODELS == ("qwen","qwen3","smol")*2


def test_states_and_paths():
    bodies = dict(zip(p.library(),p.library()))
    data = {c:1 for c in p.panel() if c.stage=="direct"}
    for j,b,k in product(range(12),range(2),range(2)):
        def text(a,h):
            return p.payload(p.Case(0,j,a,h,b,k),data,bodies)["messages"][1]["content"]
        for a in ("carry","reset"):
            assert len(set(text(a,h) for h in range(4)))==1
        assert text("carry",0)!=text("reset",0)
        assert text("carry",0).count("= Yes")==2
        assert [text("direct",h) for h in range(4)]==[text("repeat",h) for h in range(4)]
        lines = [[z for z in text("direct",h).splitlines() if z.startswith("Key:")] for h in range(4)]
        assert lines[0]==lines[1][::-1]==lines[2]==lines[3][::-1]
        data[p.Case(0,j,"direct",0,b,k)] = 0
        assert text("carry",0)!=text("carry",1)
        data[p.Case(0,j,"direct",0,b,k)] = 1


def test_edge_equivalence_and_anonymous_shapes():
    for x in product([0,1],repeat=4):
        e = score.feature(x,"edges")
        assert sum(e)%2==0
        for y in product([0,1],repeat=4):
            assert (score.feature(y,"edges")==e)==(x==y or all(a!=b for a,b in zip(x,y)))
        a,b,c,d = x
        for z in ((c,a,d,b),(b,a,d,c),x[::-1],tuple(1-u for u in x)):
            assert score.feature(x,"shape")==score.feature(z,"shape")


def test_no_leakage():
    for r,j,src in product(range(6),range(12),range(3)):
        source = score.folds(r,j,src)
        assert len(set(source))==(8 if src==r%3 else 16)
        assert all(s%3==src and s!=r and k%3!=j%3 for s,k in source)


def test_ties_and_threshold():
    for n in range(1,5):
        wins = score.predict((0,), [(0,)]*n+[(1,)]*(4-n),1)
        assert sum(score.credit(wins,i) for i in range(4))==12
    matrices = {a:{"edges":{f"{i}{j}":{"twelfths":k} for i,j in product(range(3),repeat=2)}}
                for a,k in [("direct",289),("reset",288)]}
    assert score.outcome(matrices)=="supports"
    matrices["reset"]["edges"]["01"]["twelfths"]=290
    assert score.outcome(matrices)=="refutes"
    matrices["reset"]["edges"]["01"]["twelfths"]=0
    matrices["direct"]["edges"]["01"]["twelfths"]=287
    assert score.outcome(matrices)=="refutes"


def test_blind_constant_and_distinct_codes():
    for words, expected in [([0]*4,288),([0,1,3,6],1152)]:
        # 0,1,3,6 represent four distinct complement classes.
        t = {("direct",s,j,h):tuple((words[h]>>k)&1 for k in range(4))
             for s,j,h in product(range(6),range(12),range(4))}
        table = score.directions(t,"direct","edges")
        assert all(v["twelfths"]==expected and v["n"]==96 for v in table.values())


@pytest.fixture(scope="module")
def panel():
    rows=[p.HEADER]
    data={}
    rng=random.Random(615)
    bodies={x:x for x in p.library()}
    for c in p.panel():
        key=p.digest(p.payload(c,data,bodies))
        y=rng.randrange(2) if c.stage=="direct" else p.gold(c)
        rows.append([*c,y,127,2,key])
        data[c]=y
    return rows


def save(path,rows):
    with path.open("w",newline="") as f:
        csv.writer(f,lineterminator="\n").writerows(rows)
    return path


def test_control(panel,tmp_path):
    data,info=score.load(save(tmp_path/"a.csv",panel))
    report=score.score(data,info)
    assert report["roles"]["quotes"]["reset"]["order"]["bits"]==0
    assert all(z["twelfths"]==288 for z in report["matrices"]["reset"]["edges"].values())
    output=list(verify.lines(data,report))
    verify.compare(data,report,output)
    output[22]=output[23]
    with pytest.raises(ValueError):
        verify.compare(data,report,output)


@pytest.mark.parametrize("fault",["omit","extra","duplicate","gate","hash","answer","tokens","carry"])
def test_reject(panel,tmp_path,fault):
    rows=[x.copy() for x in panel]
    if fault=="omit":
        rows.pop()
    elif fault=="extra":
        rows.append(rows[-1])
    elif fault=="duplicate":
        rows[2]=rows[1]
    elif fault=="gate":
        rows[3][3]=7
    elif fault=="hash":
        rows[-1][-1]="0"*64
    elif fault=="answer":
        rows[1][6]=2
    elif fault=="tokens":
        rows[1][7]=2049
    else:
        next(row for row in rows if row[2]=="direct")[6]^=1
    with pytest.raises(ValueError):
        score.load(save(tmp_path/"bad.csv",rows))
