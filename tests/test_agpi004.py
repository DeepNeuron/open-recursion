"""Finite lower-bound attacks, nonlinear transfer and frozen-reader replay."""
from itertools import combinations
import json

import pytest
import yaml

from research.agpi004 import attack, discovery as d, panel, score

HERE = score.HERE


def test_observation_table():
    rows = list(attack.table())
    assert len(rows)==len(d.WORLD)==192
    for key,obs,t,packed in rows:
        world = (obs[0],*key)
        assert obs==d.measure(world)
        assert d.identify(obs)==key
        assert t==d.step(*world,3,1)[1]
        assert packed==d.step(*world,32,1)[1]


def test_census():
    result = d.census()
    assert result=={**result,"spurious":52,"transfers":3072,"five_step_trajectories":18432}
    assert result["histogram"]=={1:176,2:4,4:4,5:4,6:4}
    assert json.loads(json.dumps(result))==json.loads((HERE/"census.json").read_text())


def test_wrong_shear():
    matches = d.fit((10,12,48))
    assert (1,0,2) in matches and (0,2,0) in matches
    assert d.predict((1,0,2),10,3,1)==142
    assert d.predict((0,2,0),10,3,1)==118


def test_single_power_filter():
    for w in d.WORLD:
        obs = d.measure(w)
        sols = set(d.fit(obs)) & {d.coeff(*h) for h in d.SHAPES}
        assert sols=={d.coeff(*w[1:])}


@pytest.mark.parametrize("obs",[(8,8,64),(12,0,0),(16,7,28),(16,84,336),(15,3,13)])
def test_invalid_observation(obs):
    with pytest.raises(ValueError):
        d.identify(obs)


def test_attack():
    out = attack.run()
    assert json.loads(json.dumps(out))==json.loads((HERE/"attack.json").read_text())
    for n,hist in out["hard_certificates_by_cost"].items():
        assert [next(i for i,x in enumerate(hist[t]) if x)
                for t in ("known","shared","independent")]==[n,n+2,3*n]
    assert out["packed_unique"]==192


def test_rivals():
    for pair in combinations(range(3),2):
        assert any(all(obs[i]==attack.HARD[i] for i in pair) and t!=attack.TARGET
                   for _,obs,t,_ in attack.table())


def test_changed_shear():
    left = d.measure((16,2,4))
    right = d.measure((16,3,6))
    assert left[:2]==right[:2]
    assert d.predict((0,4,0),right[0],3,1)==448
    assert d.step(16,3,6,3,1)[1]==1312


def test_lossy():
    assert d.q((0,4,0),1)==4+d.q((0,4,0),0)
    assert d.step(16,2,4,1,0)[1]!=d.step(16,2,4,0,4)[1]


def test_resonance():
    assert all(1+4*k!=4*k for k in range(-6,7))


def test_frozen():
    pre = yaml.safe_load((HERE.parents[1]/"prereg/PRE-8106.yaml").read_text())
    assert panel.panel_hash()==pre["evaluation_data_sha256"]
    assert len(list(panel.schedule()))==174


def test_report():
    r = score.report(HERE/"panel.csv")
    assert json.loads(json.dumps(r))==json.loads((HERE/"report.json").read_text())
    assert r["verdict"]=="refutes"
    assert r["totals"]["control"]==6
    assert r["totals"]["slots"]["exact"]==4
    assert r["totals"]["free"]["exact"]==0


def test_positive_channel():
    a = {f"copy{i}":i for i in range(1,7)}
    a.update(new=3,reuse=1,newGiven=3,reuseGiven=1,echo=b"v+5*x^2")
    for i,obs in enumerate(panel.READINGS):
        p,k = d.identify(obs)
        a[f"p{i}"],a[f"k{i}"] = p,k
        a[f"free{i}"] = f"{k}*x^{p}+v".encode()
    assert score.role(a)["passed"]
    a["p0"]=9
    assert score.role(a)["passed"]
    a["echo"]=b""
    assert not score.role(a)["passed"]
    a["p0"]=2
    assert score.role(a)["passed"]
    a["new"]=1
    assert not score.role(a)["passed"]


def test_projection_rejected():
    assert score.assess({(2,0):4},(2,4))==(0,0,0)
    assert score.assess({(0,1):1,(2,1):4},(2,4))==(0,0,0)
    assert score.assess(score.parse(b"v+x*x*4"),(2,4))==(1,1,16)


@pytest.mark.parametrize("mutation",["missing","swap","duplicate","digest","scores","text"])
def test_mutations(tmp_path,mutation):
    lines = (HERE/"panel.csv").read_text().splitlines()
    if mutation=="missing":
        lines.pop()
    elif mutation=="swap":
        lines[1],lines[2]=lines[2],lines[1]
    elif mutation=="duplicate":
        lines.append(lines[1])
    else:
        fields = lines[1].split(",")
        fields[{"digest":3,"scores":5,"text":14}[mutation]]="h00"
        lines[1]=",".join(fields)
    f = tmp_path/"bad.csv"
    f.write_text("\n".join(lines)+"\n")
    with pytest.raises(ValueError):
        score.load(f)
