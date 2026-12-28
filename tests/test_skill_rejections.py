"""Adversarial synthetic panels, exhaustive ordered-pair patterns and zero coverage."""
import csv
from itertools import combinations, permutations, product
from collections import Counter

import pytest
import yaml

from calibration.hermes_desk.skill_rejections import protocol as p, score, verify


def test_frozen_materials():
    pre=yaml.safe_load((p.HERE.parents[2]/"prereg/PRE-5828.yaml").read_text())
    assert p.panel_hash()==pre["evaluation_data_sha256"]
    assert len(set(p.panel()))==672
    assert len(set(p.library()))==49
    assert p.MODELS==("qwen","qwen3","smol")*2
    bodies={x:x for x in p.library()}
    for g in p.DIGITS:
        for i in range(3):
            rows=[p.request((0,"J",g,t+str(i)),bodies).split("|")[1]
                  for t in ("early","late")]
            a,b=rows
            assert a[:8]==b[8:16] and a[8:16]==b[:8]
            assert a[16:]==b[16:]==f"J={g}~"*4
            assert str(g) not in a[:16]
        assert {p.old(g,h) for h in p.PATHS[:3]}==set(p.DIGITS)-{g}


def test_exhaustive_choice_systems():
    for top in p.DIGITS:
        menus=p.menus(top)
        left=menus[10]
        kinds=Counter()
        for y in product(*menus[4:10]):
            possible=[r for r in permutations(left) if all(
                min(m,key=r.index)==v for m,v in zip(menus[4:10],y,strict=True))]
            kind,rank=score.reconstruct(left,y)
            kinds[kind]+=1
            assert possible==([rank] if rank else [])
        assert kinds==dict(order=6,cycle=2,reversal=56)


def test_wrong_top_and_ties():
    z=((12,12,0,0),)*13
    r=score.analyze(z)
    assert r["mask"]==(1,2,3,4) and r["rank"]==(2,3,4)
    assert r["stats"]["pairs_outside"]==6 and r["stats"]["triples_outside"]==2
    assert r["stats"]["plain_any_tie"]==1
    for m in permutations(p.DIGITS):
        q=tuple(-m.index(i) for i in p.DIGITS)
        a=score.analyze((q,)*13)
        assert a["mask"]==m and a["status"]=="joint"


def test_rank_distances():
    for left in combinations(p.DIGITS,3):
        for a,b in product(permutations(left),repeat=2):
            assert score.distance(a,b)==score.distance(b,a)
            assert score.distance(a,b)+score.distance(a,b[::-1])==3
            assert (score.distance(a,b)==0)==(a==b)
    with pytest.raises(ValueError):
        score.distance((1,2,3),(2,3,4))


def test_boundaries():
    assert score.verdict({"m":dict(n=224,joint=113)})=="supports"
    assert score.verdict({"m":dict(n=224,joint=112)})=="refutes"
    assert score.verdict({"m":dict(n=224,joint=224),"n":dict(n=224,joint=110)})=="refutes"


def make(path,mode):
    bodies={x:x for x in p.library()}
    rows=[p.HEADER]
    for c in p.panel():
        g=c[2] if mode!="constant" else 1
        mask=(g,)+tuple(i for i in p.DIGITS if i!=g)
        a,b,d=mask[1:]
        z=[tuple(-mask.index(i) for i in p.DIGITS)]*13
        def promote(i,digit):
            z[i]=tuple(7 if x==digit else 0 for x in p.DIGITS)
        if mode=="reversal": promote(5,b)
        if mode=="cycle":
            for i in (6,7): promote(i,d)
        if mode=="rank":
            for i in (4,5,12): promote(i,b)
        if mode=="triple": promote(10,d)
        rows.append([*c,p.digest(p.request(c,bodies)),44,score.digits(mask),
                     *[x for v in z for x in v]])
    save(path,rows)
    return rows


def save(path,rows):
    with path.open("w",newline="") as f:
        csv.writer(f,lineterminator="\n").writerows(rows)


@pytest.mark.parametrize("mode",[*score.OUTCOMES,"constant"])
def test_outcomes(tmp_path,mode):
    path=tmp_path/"demo.csv"
    make(path,mode)
    panel=score.load(path)
    result=score.score(*panel)
    assert result["all"]["joint" if mode=="constant" else mode]==672
    assert result["verdict"]==("supports" if mode in ("constant","joint") else "refutes")
    assert len(result["eligible"])==(0 if mode=="constant" else 24)
    assert result["stale"]["early"]["clean"]*3==result["stale"]["early"]["n"]
    for item in result["pairs"].values():
        assert sum(item["mask"])==item["n"]
        assert sum(item["reconstructed"])==item["covered"]
    lines=list(verify.transcript(*panel))
    verify.compare(panel,lines)
    lines[0]=lines[1]
    with pytest.raises(ValueError): verify.compare(panel,lines)


@pytest.mark.parametrize("fault",["omit","extra","swap","hash","length","mask","plain","pair","width"])
def test_corruption(tmp_path,fault):
    f=tmp_path/"demo.csv"
    r=make(f,"joint")
    if fault=="omit": r.pop()
    if fault=="extra": r.append(r[1])
    if fault=="swap": r[1],r[2]=r[2],r[1]
    if fault=="hash": r[2][4]=""
    if fault=="length": r[2][5]=2
    if fault=="mask": r[1][6]="0000"
    if fault=="plain": r[1][11+int(r[1][6][1])-1]=100
    if fault=="pair": r[1][55+int(r[1][6][2])-1]=100
    if fault=="width": r[1].pop()
    save(f,r)
    with pytest.raises(ValueError): score.load(f)


def test_minimum_edits_by_enumeration():
    for top in p.DIGITS:
        left=p.menus(top)[10]
        pairs=p.menus(top)[4:10]
        for choices in product(*pairs):
            kind,_=score.reconstruct(left,choices)
            edits=min(sum(y!=min(m,key=rank.index) for m,y in zip(pairs,choices,strict=True))
                      for rank in permutations(left))
            flips=sum(x!=y for x,y in zip(choices[::2],choices[1::2],strict=True))
            assert edits==flips+2*(kind=="cycle")
