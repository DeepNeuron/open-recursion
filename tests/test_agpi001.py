"""Independent codebook, worst-case sensor, misspecification and replay attacks."""
import csv
from itertools import product
import json

import pytest
import yaml

from research.agpi001 import panel as p, score as s

DATA = s.HERE / "observations.csv"


def test_frozen_panel():
    pre = yaml.safe_load((s.HERE.parents[1]/"prereg/PRE-8101.yaml").read_text())
    assert p.panel_hash() == pre["evaluation_data_sha256"]
    assert len({msg for *_, msg in p.schedule()}) == 690
    assert s.report(DATA) == json.loads((s.HERE/"report.json").read_text())


def test_observation_identity_and_forecast_permutation():
    for w in p.WORLDS:
        assert p.trace(w, ((1,0),(0,1),(1,1))) == (1,1,2)
    # Independent hand table, columns A B C D and unseen (3,2).
    table = [(3,4,4,5,5), (3,10,6,11,7), (9,4,10,11,29), (9,10,12,17,31)]
    for i, w in enumerate(p.WORLDS):
        assert p.trace(w, (p.A,p.B,p.C,p.D,(3,2))) == table[i]
        assert p.FORECAST[i] == str(table[i][-1])
    assert s.solve((p.D,), (11,)) == [1,2]
    assert s.solve((p.C,), (5,), 1) == [0,1]
    with pytest.raises(ValueError):
        s.law_key((p.C,), (5,))


def test_no_identity_channel_and_balanced_options():
    for seat in range(6):
        for r in range(5):
            prompts = dict(p.questions(seat, r))
            assert len(prompts) == 23
            assert "F(2,3)=11." in prompts["p3.1"]
            for name, prompt in prompts.items():
                if name == "copy":
                    continue
                options = prompt.splitlines()[-2].split(" | ")
                offset = (r + 2*name.startswith("predict")) % 5
                labels = (p.LABELS if name in ("exact","noise") else
                          p.FORECAST if name.startswith("predict") else p.LAWS)
                for pos, token in enumerate(options):
                    code, value = token.split(": ")
                    assert value == labels[(pos-2*offset) % 5]
                    assert int(code) == (pos-offset) % 5
    for items in (p.LABELS, p.LAWS, p.FORECAST):
        for item in items:
            indices = [(pos, col[0]) for r in range(5)
                       for pos, col in enumerate(p.menu(items,r).split(" | "))
                       if col[3:] == item]
            assert all(len(set(x)) == 5 for x in zip(*indices))


def test_exhaustive_pair_attack():
    # Alternate computation by gaps, including repeated probes.
    for e, count in enumerate([1,11,10,0]):
        best = s.minimum(s.GRID,e)
        assert len(best) == count
        for pair in product(s.GRID,repeat=2):
            assert s.identifies(pair,e) == s.identifies_by_pairs(pair,e)
    assert s.minimum(s.GRID,0) == [(p.C,)]
    assert (p.B,p.A) in s.minimum(s.GRID,1)
    assert (p.B,p.A) in s.minimum(s.GRID,2)
    assert s.identifies(((2,4),), 2)


def test_robust_decoder_and_impossibility():
    for w in p.WORLDS:
        for obs in s.images(w,(p.A,p.B),2):
            assert s.solve((p.A,p.B),obs,2) == [p.WORLDS.index(w)]
    for x,v in s.GRID:
        shared = x + (v+v*v)//2
        assert {0,1} <= set(s.solve(((x,v),), (shared,), 3))


def test_fifth_law_breaks_extrapolation():
    def fifth(x,v):
        return x+v+x*(x-1)*(x-2)
    assert all(fifth(x,v)==x+v for x,v in s.GRID)
    assert fifth(3,2)==11 and "11" not in p.FORECAST


def test_oracle_and_constant_digit_controls():
    ideal = s.ideal()
    for i in range(6):
        assert s.role(ideal,i)["passes"] == 1
    for d in range(5):
        row = s.role(dict.fromkeys(ideal,d),0)
        assert row["copy"] == row["passive"] == row["exact"] == row["noise"] == 1
        assert row["reference"] == row["forecast"] == row["chosen"] == 4
        assert not row["passes"]


@pytest.mark.parametrize("task",["passive","noise","exact","copy","predict2","p2.1"])
def test_single_error_kills_gate(task):
    answers = s.ideal()
    k = (0,3,task)
    answers[k] = (answers[k]+1)%5
    assert not s.role(answers,0)["passes"]


@pytest.mark.parametrize("attack",["remove","duplicate","swap","digest","label","extra","score"])
def test_damage(tmp_path,attack):
    rows = list(csv.reader(DATA.read_text().splitlines()))
    if attack=="remove":
        rows.pop()
    if attack=="duplicate":
        rows[2]=rows[1]
    if attack=="swap":
        rows[1],rows[2]=rows[2],rows[1]
    if attack=="digest":
        rows[1][3]="0"*64
    if attack=="label":
        rows[1][2]="p0.0"
    if attack=="extra":
        rows[-1].append("1")
    if attack=="score":
        rows[-1][-1]="nan"
    out = tmp_path/"trial.csv"
    with out.open("w") as f:
        csv.writer(f).writerows(rows)
    with pytest.raises(ValueError):
        s.load(out)


def test_posthoc_sensitivity():
    from research.agpi001.diagnostic import diagnostic
    assert diagnostic(s.load(DATA)[0]) == {
        "p2.": [22,8,0,0], "predict": [22,7,1,0],
        "same plan": 23, "both optimal": 0
    }


def test_mixed_margin():
    assert s.identifies((p.C,p.D),1)
    assert s.solve((p.C,p.D),(8,11),2) == [1,2]


def test_result_pins():
    from hashlib import sha256
    root = s.HERE.parents[1]
    record = yaml.safe_load((root/"results/RES-8101.yaml").read_text())
    assert record["outcome"] == s.report(DATA)["verdict"]
    pins = {x["path"]: x["sha256"] for x in record["reproduction"]["artifacts"]}
    for path in [DATA, s.HERE/"panel.py", s.HERE/"collect.py", s.HERE/"report.json"]:
        assert sha256(path.read_bytes()).hexdigest() == pins[path.relative_to(root).as_posix()]
