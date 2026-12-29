"""Cross-check raw microscopic sums, sensor collisions and reader gates."""
from fractions import Fraction as Q
from itertools import product
import json

import pytest
import yaml

from research.agpi006 import attack, panel, scale, score

HERE = score.HERE
NULL = scale.PROFILES[0]


def test_profiles():
    assert len(set(scale.PROFILES))==33
    assert len(set(map(scale.trace,scale.PROFILES)))==33
    for p in scale.PROFILES:
        assert scale.first(scale.trace(p))==p[1]
        assert scale.limit(p)==(12+2*p[2] if p[0]=="single" else 12)


def test_every_moment():
    assert attack.check_moments(scale)==1056


def test_innovation_laws():
    for law,pmf in attack.LAWS.items():
        m = [sum(p*x**i for x,p in pmf.items()) for i in range(5)]
        assert m[:4]==[1,0,1,0]
        assert m[4]-3==scale.CUMULANTS[law]


@pytest.mark.parametrize("law",attack.LAWS)
@pytest.mark.parametrize("s",(-1,1))
def test_exact_microscopic_path_enumeration(law,s):
    # One lag-one channel at n=2. Directly integrate the three shared draws.
    pmf = attack.LAWS[law]
    v = m4 = Q(0)
    for x,y,z in product(pmf,repeat=3):
        prob = pmf[x]*pmf[y]*pmf[z]
        total = (y+s*x)+(z+s*y)
        v+=prob*total**2
        m4+=prob*total**4
    # Add ten independent unit-variance streams over two steps.
    assert ((v+20)/2,(m4-3*v*v+20*scale.CUMULANTS[law])/4)==scale.moments(
        ("single",1,s),law,2)


def test_invisible_and_return():
    for j,s in product(range(1,9),(-1,1)):
        L=2**(j-1)
        b=("balanced",j,s)
        for n in range(1,4*L+3):
            v=scale.moments(b,"binary",n)[0]
            assert (v!=12)==(L<n<4*L)
        assert scale.moments(b,"binary",2*L)[0]==12+2*s
        assert scale.moments(b,"binary",4*L)!=scale.moments(NULL,"binary",4*L)
        assert sum(x!=12 for x in scale.trace(b))==1


def test_unbounded_lag():
    for h in (1,4,33,64,129,1000):
        for s in (-1,1):
            p = ("single",h.bit_length()+1,s)
            weights = attack.sources(p,h)
            # Symmetric innovations make signs immaterial for disjoint draws.
            assert weights[1]+weights[-1]==12*h and set(weights)<={1,-1}
            assert scale.limit(p)!=12


def test_rescaling():
    for n in (1,2,7,64,65536):
        a,b = (scale.moments(NULL,law,n) for law in attack.LAWS)
        assert a[0]==b[0]==12 and n*(b[1]-a[1])==36
        for p in scale.PROFILES:
            assert abs(scale.moments(p,"binary",n)[1])*n<=192


def test_exact_minima_and_attack():
    report=scale.report()
    assert json.loads(json.dumps(report))==json.loads((HERE/"worlds.json").read_text())
    summary = report["designs"]
    assert attack.check_designs(summary)==2304
    for target,h in summary.items():
        assert h["full_failure_radius"]=="1/2"
        assert h["errors"]["1/2"]==dict(minimum=None,plans=[])
        for r in ("0","1/4"):
            plan=([8] if r=="0" else [7,8]) if target=="limit" else list(scale.SCALES)
            assert h["errors"][r]==dict(minimum=len(plan),plans=[plan])


def test_resolution_boundary():
    a=scale.trace(("single",1,1))
    b=scale.trace(("balanced",8,1))
    assert b[-1]-a[-1]==Q(1,128)
    data=scale.report()["designs"]["limit"]
    assert data["last_failure_radius"]=="1/256"
    assert scale.trace(("single",8,1))==(12,)*7+(13,)


def test_prompt_contract():
    plan=yaml.safe_load((HERE.parents[1]/"prereg/PRE-8110.yaml").read_text())
    assert panel.panel_hash()==plan["evaluation_data_sha256"]
    items=list(panel.schedule())
    assert len(items)==len(set(msg for *_,msg in items))==714
    assert [tuple(panel.trace(*c)) for c in panel.CASES]==list(map(scale.trace,scale.PROFILES))
    for _,k,msg in panel.tasks(0):
        if k.startswith("given"):
            plain=msg.split("The verified")[0]
            matching=[(i,a) for i,c in enumerate(panel.CASES) for a in ("first","survive")
                      if panel.task("You are quotes. ",c,a).startswith(plain)]
            assert len(matching)==1
            i,arm=matching[0]
            assert int(k[-1])==score.labels()[i][int(arm=="survive")]


def test_gate():
    keys=score.labels()
    a = {f"copy{i}":i for i in range(9)}
    a.update({f"given{m}{v}":v for m,v in panel.CONTROL})
    a.update(score.AUX)
    for i,(j,v) in enumerate(keys):
        a[f"first{i}"]=j
        a[f"derive{i}"]=a[f"survive{i}"]=v
    r=score.evaluate(a,keys)
    assert r["passed"] and r["arms"]["derive"]["pairs"]==16
    for k in a:
        assert not score.evaluate({**a,k:(a[k]+1)%score.width(k)},keys)["passed"]


def test_archive():
    r=score.report(HERE/"panel.csv")
    assert json.loads(json.dumps(r))==json.loads((HERE/"report.json").read_text())
    assert r["constant_per_role"]==dict(first=4,always_yes=16,always_no=17,matched_pairs=0)


@pytest.mark.parametrize("edit",["header","missing","extra","swap","hash","value","block"])
def test_reject_bad_data(tmp_path,edit):
    lines=(HERE/"panel.csv").read_text().splitlines()
    if edit=="header":
        lines[0]="bad"
    elif edit=="missing":
        lines.pop()
    elif edit=="extra":
        lines.append(lines[-1])
    elif edit=="swap":
        lines[1],lines[2]=lines[2],lines[1]
    else:
        fields=lines[1].split(",")
        fields[{"hash":3,"value":7,"block":1}[edit]]="01"
        lines[1]=",".join(fields)
    path=tmp_path/"changed.csv"
    path.write_text("\n".join(lines)+"\n")
    with pytest.raises(ValueError):
        score.load(path)


def test_tie_and_width(tmp_path):
    lines=(HERE/"panel.csv").read_text().splitlines()
    for i in (2,11):
        lines[i]=",".join(lines[i].split(",")[:4]+["2","2"]+["3"]*7+["4"])
    path=tmp_path/"changed.csv"
    path.write_text("\n".join(lines)+"\n")
    a=score.load(path)[0]
    assert a["copy1"]==2 and a["survive0"]==0


def test_exploratory_fourth_meter():
    from research.agpi006 import fourth
    r = fourth.report()
    assert r["distinct_K"]==52 and r["ties"]==14
    assert r["only_early_balanced_sign_ties"]
    assert r["target_failure_radius"]=="1/65536"
    assert json.loads(json.dumps(r))==json.loads((HERE/"fourth.json").read_text())
    for kind,j,s in scale.PROFILES:
        p=(kind,j,s)
        lag = 2**(j-1) if j else 0
        if kind=="null":
            expected=3072
        elif kind=="single":
            expected=6656-14*lag if s==1 else 2560+2*lag
        elif lag==128:
            expected=6656 if s==1 else 2560
        else:
            expected=12288-72*lag
        for law,k in scale.CUMULANTS.items():
            assert 65536*scale.moments(p,law,256)[1]==k*expected
