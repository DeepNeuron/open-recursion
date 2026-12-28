"""Only synthetic decisions, including selective return and universal forgetting."""
import csv
from itertools import product

import pytest
import yaml

from calibration.hermes_desk.skill_scars import protocol as p, score, verify


def test_materials():
    pre=yaml.safe_load((p.HERE.parents[2]/"prereg/PRE-5827.yaml").read_text())
    assert pre["evaluation_data_sha256"]==p.panel_hash()
    assert len(set(p.panel()))==720
    assert len(set(p.library()))==72
    assert p.MODELS==("qwen","qwen3","smol")*2
    bodies={x:x for x in p.library()}
    for b in score.BLOCKS:
        parts=[p.request(b+(h,),bodies).split("|") for h in p.PATHS]
        assert len({tuple(v[3:]) for v in parts})==1
        assert not any(d in "".join(parts[0][4:]) for d in "123")
        for a,c in zip(parts[:2],parts[2:4]):
            assert a[1:3]==c[1:3][::-1]
        assert b[1]+"=" not in "".join(parts[4][1:3])
        assert {p.old(b[-1],h) for h in p.PATHS[:2]}=={1,2,3}-{b[-1]}


def write(path,mode="selective"):
    bodies={x:x for x in p.library()}
    rows=[p.HEADER]
    for c in p.panel():
        s,k,g,h=c
        o=p.old(g,h)
        choice=[o or g,g,g,g,g,g,1,1,1,1]
        if h.startswith("late"):
            choice[4]=choice[5]=o
        if mode=="flat":
            choice[4]=choice[5]=1
        if mode=="sham":
            choice[3]=choice[4]
        if mode=="one" and s%3!=1:
            choice[2]=g%3+1
        if mode=="unlearned":
            choice[0]=g
        z=[-5 if x==j else -8 for x in choice for j in range(1,4)]
        rows.append([*c,p.digest(p.request(c,bodies)),44,5,12,12,36,*z])
    with path.open("w",newline="") as f:
        csv.writer(f,lineterminator="\n").writerows(rows)
    return rows


@pytest.mark.parametrize("mode,expected",[("selective","supports"),("flat","refutes"),
    ("one","inconclusive"),("unlearned","inconclusive"),("sham","refutes")])
def test_outcomes(tmp_path,mode,expected):
    f=tmp_path/"toy.csv"
    write(f,mode)
    data=score.load(f)
    result=score.score(*data)
    assert result["verdict"]==expected
    for stage in result["tables"]["matched"].values():
        assert stage["clean"]["net"]==0
        assert stage["clean"]["both"]==0
        for a in stage.values():
            assert a["old"]+a["foil"]+a["correct"]==a["n"]
    if mode=="selective":
        assert result["tables"]["matched"]["long"]["late"]["both"]==144
        lines=list(verify.transcript(data))
        verify.compare(data,lines)
        lines[1]=lines[2]
        with pytest.raises(ValueError):
            verify.compare(data,lines)


@pytest.mark.parametrize("fault",["omit","duplicate","request","retained","length","reset","order","extra"])
def test_integrity(tmp_path,fault):
    f=tmp_path/"toy.csv"
    r=write(f)
    if fault=="omit": r.pop()
    if fault=="duplicate": r[2]=r[1]
    if fault=="request": r[1][4]="0"*64
    if fault=="retained": r[1][6]=0
    if fault=="length": r[1][7]=8
    if fault=="reset": r[1][-1]=42
    if fault=="order": r[1],r[2]=r[2],r[1]
    if fault=="extra": r.append(r[1])
    with f.open("w",newline="") as handle:
        csv.writer(handle).writerows(r)
    with pytest.raises(ValueError):
        score.load(f)


def test_boundaries_and_ties():
    assert score.pick((-2,-2,-2))==1
    assert score.pick((-10,1,1))==2
    for n in [22,24,40,42]:
        for margin in (1,2,3):
            tab={i:{a:dict(n=n,old=margin if a=="late" else 0,
                           net=margin if i!="sham" and a=="late" else 0)
                    for a in score.SCHEDULES} for i in ("short","long","sham")}
            expected="inconclusive" if n<24 else "supports" if margin*20>=n else "refutes"
            assert score.verdict(tab,["a","b"])[0]==expected


def test_cancellation_and_specificity():
    b=score.BLOCKS[0]
    for first,second in product(range(1,4),repeat=2):
        y={b+("early0",):(first,),b+("early1",):(second,)}
        z={c:[(1,2,3)] for c in y}
        r=score.counts(z,y,[b],"early",0)
        assert (r["net"]==2)==(first==2 and second==3)
        if first==second:
            assert r["net"]==0 and r["mean_old_minus_foil"]==0


def test_balanced_audit_rejects_constant_post_removal(tmp_path):
    from calibration.hermes_desk.skill_scars import balanced, tables
    f=tmp_path/"toy.csv"
    write(f)
    z,y,_=score.load(f)
    for c in y:
        y[c]=(*y[c][:2],1,*y[c][3:])
        z[c]=(*z[c][:2],(1,0,0),*z[c][3:])
    lines=list(balanced.analyze(z,y))
    assert len(lines)==48
    assert "matched 48 0 0" in lines and "complete 0" in lines
    assert "ability 2 240 240" in lines
    assert "ability 1 0 720" in lines
    assert tables.transitions(y,"late",4)==[0,96,0,0,192,0]
