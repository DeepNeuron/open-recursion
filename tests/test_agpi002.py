"""Regression tests for AGPI-002 including a separate finite hypothesis search."""
from itertools import product
import csv
import json

import pytest
import yaml

from research.agpi002 import panel as p, score as s

D = s.HERE
LOG = D/"panel.csv"


def test_registration_and_scores():
    pre = yaml.safe_load((D.parents[1]/"prereg/PRE-8102.yaml").read_text())
    assert pre["evaluation_data_sha256"] == p.panel_hash()
    assert len({m for *_,m in p.schedule()}) == 186
    assert json.loads(json.dumps(s.report(LOG))) == json.loads((D/"report.json").read_text())


def test_controls_and_counterfactuals():
    assert [bool(s.survivors(*case)) for case in s.TRIALS] == [1,1,0,0,0,1]
    # Discard the passive observations and the quadratic-drag alternative
    # wrongly appears defensible even with a five-unit error.
    assert abs(11-(3+2**2)) <= 5
    assert all(not s.survivors(11,r) for r in range(6))
    assert s.survivors(11,6) == [(1,1)]


def test_brute_force_interpolation():
    # Invert the entire digit cube, independently of fit() and polynomial parsing.
    candidates = [(a,b,c) for a,b,c in product(range(10),repeat=3)
                  if a-b+c == 1 and 2*a-4*b+8*c == 2]
    assert candidates == [(1,0,0),(3,3,1),(5,6,2),(7,9,3)]
    for k,y in enumerate([5,11,17]):
        [unique] = [(a,b,c) for a,b,c in candidates if 3*a-9*b+27*c+2 == y]
        assert unique == s.fit(y)
        assert s.assess(s.cubic(*unique),k) == [1,1,1,1]
    with pytest.raises(ValueError):
        s.fit(12)


def test_probe_and_labels():
    for seat in range(6):
        tasks = dict((name,(width,msg)) for name,width,msg in p.tasks(seat))
        for r in range(3):
            assert f"{(r+1)%3}: (3,2)" in tasks[f"probe{r}"][1]
        for r in range(2):
            for t in range(6):
                assert f"Reply {r} if a law still fits, {1-r} if none fits." in tasks[f"judge{r}.{t}"][1]
        for k in range(3):
            prompt = tasks[f"free{k}"][1]
            assert "(4,1)" not in prompt and "(5,3)" not in prompt
            assert "cubic" not in prompt and "a*x" not in prompt
            assert prompt.replace(f"={5+6*k} exact.","=5 exact.") == tasks["free0"][1]


@pytest.mark.parametrize("raw",[b"",b"?",b"2x+v",b"X+v",b"1/2",b"x+v # yes",
                                b"x^7",b"x**-1",b"x^v",b"x^3*v^4",b"1000001",
                                b"10**6+1",b"v(x)",b"\xff",b"x"*257,b"x+"*65+b"v"])
def test_no_repairs_or_unbounded_evaluation(raw):
    assert s.parse(raw) is None


def test_identity_and_aliases():
    assert s.parse(b"x^3-3*x^2+3*x+v") == s.parse(b"x+v+x*(x-1)*(x-2)\nignored")
    assert s.parse(b"x**2-x*x") == {}
    assert s.parse(b"-x^2") == {(2,0):-1}
    fit_only = s.parse(b"x+v+x*(x-1)*(x-2)*(x-3)")
    assert s.assess(fit_only,0) == [1,1,0,0]
    # Even the two held-out states do not certify global identity.
    twin = s.parse(b"x+v+x*(x-1)*(x-2)*(x-3)*(x-4)*(x-5)")
    assert s.assess(twin,0) == [1,1,1,0]
    assert s.value(twin,6,0) == 726


def perfect():
    a = {"echo":b"2*x+v"}
    for r in range(3):
        a[f"copy{r}"] = r
        a[f"probe{r}"] = (1+r)%3
        a[f"free{r}"] = f"x+v+{r}*x*(x-1)*(x-2)".encode()
        for j,d in zip("abc",s.fit(5+6*r)):
            a[f"slot{r}.{j}"] = d
    for r in range(2):
        for t,reject in enumerate([0,0,1,1,1,0]):
            a[f"judge{r}.{t}"] = r^reject
    return a


def test_channels_cannot_rescue_one_another():
    ideal = perfect()
    assert s.role(ideal)["passes"]
    broken = ideal | {"free0":b"?"}
    assert s.role(broken)["passes"]
    assert not s.role(broken | {"slot2.b":0})["passes"]
    assert s.role(ideal | {"slot2.b":0})["passes"]
    assert not s.role(ideal | {"slot2.b":0,"echo":b"?"})["passes"]
    for key in ("probe0","judge1.0","copy1"):
        assert not s.role(ideal | {key:0})["passes"]


@pytest.mark.parametrize("v",[0,1])
def test_constant_decisions(v):
    a = perfect()
    for r in range(2):
        for i in range(6):
            a[f"judge{r}.{i}"] = r^v
    row = s.role(a)
    assert row["correct"] == 6 and row["pairs"] == 3 and not row["passes"]


@pytest.mark.parametrize("attack",["header","swap","hash","duplicate","missing","logit","hex","stray"])
def test_corruption(tmp_path,attack):
    rows = list(csv.reader(LOG.read_text().splitlines()))
    if attack=="header":
        rows[0].pop()
    if attack=="swap":
        rows[1],rows[2]=rows[2],rows[1]
    if attack=="hash":
        rows[1][3]="0"*64
    if attack=="duplicate":
        rows[1]=rows[2]
    if attack=="missing":
        rows.pop()
    if attack=="logit":
        rows[1][4]="nan"
    if attack=="hex":
        rows[1][-1]="ha"
    if attack=="stray":
        rows[1][-1]="h00"
    out=tmp_path/"bad.csv"
    with out.open("w") as f:
        csv.writer(f).writerows(rows)
    with pytest.raises(ValueError):
        s.load(out)


def test_post_hoc_evidence_sensitivity():
    rows = s.load(LOG)
    for a in rows:
        assert len({a[f"probe{i}"] for i in range(3)}) == 1
        assert a["free0"] == a["free1"] == a["free2"]
        assert all(a[f"slot1.{j}"] == a[f"slot2.{j}"] for j in "abc")
    # Individual response changes can cancel in the aggregate.
    assert [sum(a[f"judge{r}.{i}"]^r for r in range(2) for a in rows)
            for i in range(6)] == [5,5,5,5,4,4]


def test_decision_is_not_unique_repair():
    assert not s.survivors(14,3)
    assert [k for k in range(8) if abs(5+6*k-14)<=3] == [1,2]
    assert [k for k in range(8) if abs(5+6*k-11)<=6] == [0,1,2]


def test_unknown_is_not_one_of_original_laws():
    for k,expected in enumerate([(5,8),(29,68),(53,128)]):
        fitted = s.cubic(*s.fit(s.READINGS[k]))
        assert tuple(s.value(fitted,*q) for q in s.CHECK) == expected
        assert any(fitted==s.parse(poly) for poly in
                   (b"x+v",b"x+v^2",b"x^3+v",b"x^3+v^2")) == (k==0)
