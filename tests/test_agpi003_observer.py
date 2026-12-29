import csv
import json

import pytest
import yaml

from research.agpi003 import observer as o, panel as p

D = o.HERE
LOG = D/"observations.csv"


def test_registration_and_replay():
    assert p.panel_hash()==yaml.safe_load((D.parents[1]/"prereg/PRE-8104.yaml").read_text())["evaluation_data_sha256"]
    assert len({m for *_,m in p.schedule()})==126
    assert o.evaluate(o.load(LOG))==json.loads((D/"observer.json").read_text())


def test_match_menus():
    for s,r,t,msg in p.schedule():
        if t=="copy":
            continue
        i = int(t[-1])
        assert f"{(i+r)%3} means {i+1}" in msg
        assert "g(1)=g(2)=g(3)=45" in msg
        assert (f"proof gives minimum {i+1}" in msg)==t.startswith("given")


def test_full_gate_and_no_rescue():
    ideal = {(s,r,t):r if t=="copy" else (int(t[-1])+r)%3 for s,r,t,_ in p.schedule()}
    assert o.evaluate(ideal)["passes"]==6
    for s in range(6):
        ideal[s,0,"derive0"]=1
    assert o.evaluate(ideal)["verdict"]=="refutes"
    for s in range(6):
        ideal[s,0,"given1"]=0
    assert o.evaluate(ideal)["verdict"]=="inconclusive"


def test_position_bias():
    a = {(s,r,t):r if t=="copy" else 0 for s,r,t,_ in p.schedule()}
    row = o.evaluate(a)
    assert row["totals"]["derive"]==dict(complete=0,constant=18,correct=[6,6,6])
    assert row["controls"]==0


@pytest.mark.parametrize("attack",["swap","duplicate","missing","hash","column","nan"])
def test_bad_panel(attack,tmp_path):
    rows = list(csv.reader(LOG.read_text().splitlines()))
    if attack=="swap":
        rows[1],rows[2]=rows[2],rows[1]
    if attack=="duplicate":
        rows[1]=rows[2]
    if attack=="missing":
        rows.pop()
    if attack=="hash":
        rows[1][3]="0"*64
    if attack=="column":
        rows[-1].pop()
    if attack=="nan":
        rows[1][5]="nan"
    path=tmp_path/"bad.csv"
    with path.open("w") as f:
        csv.writer(f).writerows(rows)
    with pytest.raises(ValueError):
        o.load(path)
