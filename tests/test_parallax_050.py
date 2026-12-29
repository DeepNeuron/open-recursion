from contextlib import nullcontext
from collections import Counter
import hashlib
import json
import random
import shutil

import pytest
import yaml

from calibration.hermes_desk.p050 import protocol as p, score, collect


def fixture(fn=p.solve):
    return [(c, fn(c), 44) for c in p.panel()]


def test_frozen_and_balanced():
    root = score.HERE.parents[2]
    pre = yaml.safe_load((root/"prereg/PRE-5750.yaml").read_text())
    assert pre["evaluation_data_sha256"] == hashlib.sha256((score.HERE/"protocol.py").read_bytes()).hexdigest()
    cases = list(p.panel())
    assert len(cases) == p.CALLS == 504 and cases == list(p.panel())
    assert len({json.dumps(p.messages(c)) for c in cases}) == 504
    assert Counter(p.MODELS) == {"qwen": 2, "qwen3": 2, "smol": 2}
    for seat in range(6):
        assert [p.STAGES[c.part] for c in cases if c.seat == seat] == sum(
            ([i]*n for i,n in enumerate([4,8,8,16,48])), [])
        for i in range(11):
            for form in range(2):
                group = list(p.cells(seat,form,i))
                bits = [p.solve(c) for c in group]
                assert bits.count("0") == bits.count("1") == len(group)//2
                for a,b in zip(bits[::2], bits[1::2]):
                    assert (a == b) == (i in (4,8,10))


def test_oracle_constant_and_reversal():
    for fn, pattern, verdict in [(p.solve,"11111","supports"), (lambda c:"0","00000","inconclusive"),
                                (lambda c:str(1-int(p.solve(c))),"00000","inconclusive")]:
        data, words = score.pool(fixture(fn))
        assert len(words) == 12 and all(len(w) == 42 for w in words)
        assert len(score.totals(data)) == 110
        assert data["profiles"][pattern] == 6
        assert score.summary(data["profiles"])[-1] == verdict
    constant = score.pool(fixture(lambda c:"1"))[0]
    assert constant["parts"]["copy"][0] == [6,0,0]
    assert constant["parts"]["predict_control"][1] == [12,0,6]


def test_response_switch_and_control_shortcuts():
    data,_ = score.pool(fixture(lambda c:str(c.bit)))
    assert data["profiles"]["10000"] == 6
    assert data["parts"]["conditional"][0] == [12,12,6]
    def fails_control(c):
        if c.part in (4,8,10):
            return p.solve(c._replace(part=c.part-1))
        return p.solve(c)
    data,_ = score.pool(fixture(fails_control))
    assert data["profiles"]["11100"] == 6
    assert data["structure"] == 6 and data["predictions"] == 0
    def ignores_inversion(c):
        return p.solve(c._replace(part=c.part-2)) if c.part >= 9 else p.solve(c)
    data,_ = score.pool(fixture(ignores_inversion))
    assert data["profiles"]["11110"] == 6
    assert data["parts"]["archive"][0] == [0,12,0]


def test_late_pass_and_single_form():
    for key in score.MASKS:
        def fn(c):
            skip = key[p.STAGES[c.part]] == "0" and c.form
            return str(int(p.solve(c)) ^ int(skip))
        d,_ = score.pool(fixture(fn))
        assert d["profiles"][key] == 6 and d["passes"][0] == [6]*5
        stable, prefix, violations, verdict = score.summary(d["profiles"])
        assert stable == [int(b)*6 for b in key]
        depth = len(key)-len(key.lstrip("1"))
        assert prefix == [6]*depth+[0]*(5-depth)
        assert violations == (6 if "1" in key[depth:] else 0)
        assert verdict == ("refutes" if violations else "supports" if depth == 5 else "inconclusive")


def test_coverage():
    h = dict.fromkeys(score.MASKS,0)
    for n in range(3):
        h["11111"], h["11110"] = n, 6-n
        assert score.summary(h)[-1] == ("supports" if n == 2 else "inconclusive")
    h["00001"], h["11111"] = 1,1
    assert score.summary(h)[-1] == "refutes"
    for patch in ({"00000":True},{"00000":-1},{"bad":0},{"00000":1}):
        with pytest.raises(ValueError):
            score.summary({**h,**patch})


def test_panel_rejection():
    rows = fixture()
    c, a, n = rows[0]
    for bad in (rows[:-1], rows + rows[:1], rows[::-1], rows[:1]+rows[:-1],
                [(c, a, True)]+rows[1:], [(c, "10", n)]+rows[1:]):
        with pytest.raises(ValueError):
            score.pool(bad)


@pytest.mark.skipif(not shutil.which("lean"),reason="separate Lean CI")
@pytest.mark.parametrize("seed", [None, 5750])
def test_lean_counts(seed):
    rng = random.Random(seed)
    rows = fixture() if seed is None else fixture(
        lambda c: p.solve(c) if rng.random()<0.7 else str(rng.randrange(2)))
    assert score.release(rows) == score.pool(rows)[0]


@pytest.mark.parametrize("fail",[True,False])
def test_end_to_end(tmp_path,monkeypatch,fail):
    monkeypatch.setattr(collect,"inference",lambda *args: nullcontext("local"))
    cases = iter(p.panel())
    def send(url,model,messages,grammar):
        c = next(cases)
        assert model == p.MODELS[c.seat] and p.messages(c) == messages and grammar == p.GRAMMAR
        return dict(model=model, choices=[dict(message=dict(content="private" if fail else p.solve(c)),
                    finish_reason="stop")], usage=dict(prompt_tokens=43,completion_tokens=1))
    monkeypatch.setattr(collect,"request",send)
    monkeypatch.setattr(score,"release",lambda rows: score.pool(rows)[0])
    if fail:
        with pytest.raises(ValueError):
            collect.collect(None,None,tmp_path)
        assert not (tmp_path/"aggregate.json").exists()
        assert json.loads((tmp_path/"failure.json").read_text()) == dict(
            stage="format",category="ValueError",completed=0)
    else:
        collect.collect(None,None,tmp_path)
        assert json.loads((tmp_path/"aggregate.json").read_text()) == score.pool(fixture())[0]
        assert next(cases,None) is None


def test_public_constraints():
    from copy import deepcopy
    from calibration.hermes_desk.p050.replay import claims
    for fn in (p.solve,lambda c:"0",lambda c:p.solve(c) if c.part else "0"):
        d,_ = score.pool(fixture(fn))
        assert sum("consistent" in line for line in claims(d)) == 22
    for patch in [{"calls":503},{"tokens":True},{"extra":{}},{"structure":7},{"passes":[[6]*5]*2}]:
        with pytest.raises(ValueError):
            list(claims({**d,**patch}))
    corrupt = deepcopy(d)
    corrupt["parts"]["copy"][1][1] += 1
    with pytest.raises(ValueError):
        list(claims(corrupt))


@pytest.mark.skipif(not shutil.which("lean"),reason="separate Lean CI")
def test_lean_outcomes_and_rejection(tmp_path):
    import subprocess
    from calibration.hermes_desk.p050.replay import claims
    source = [(score.HERE/name).read_text() for name in ("Ladder.lean","Release.lean")]
    for i,fn in enumerate((p.solve,lambda c:"0",lambda c:p.solve(c) if c.part else "0")):
        lines = list(claims(score.pool(fixture(fn))[0]))
        source.extend(line.replace("namespace Ladder", f"namespace Experiment{i}\nopen Ladder")
                      .replace("end Ladder", f"end Experiment{i}") for line in lines)
    path = tmp_path/"Outcomes.lean"
    path.write_text("\n".join(source))
    subprocess.run(["lean","-j1",str(path)],check=True,timeout=180)
    path.write_text(path.read_text().replace("= .supports","= .refutes"))
    bad = subprocess.run(["lean","-j1",str(path)],capture_output=True,text=True,timeout=180)
    assert bad.returncode != 0 and "refutes" in bad.stdout and "verdict" in bad.stdout


def test_published_record():
    from calibration.hermes_desk.p050.replay import claims
    root = score.HERE.parents[2]
    result = yaml.safe_load((root/"results/RES-5750.yaml").read_text())
    data = json.loads((score.HERE/"pooled.json").read_text())
    assert result["prereg"] == "PRE-5750"
    assert score.summary(data["profiles"])[-1] == result["outcome"]
    assert any(f"= .{result['outcome']} " in line for line in claims(data))
    for item in result["reproduction"]["artifacts"]:
        assert hashlib.sha256((root/item["path"]).read_bytes()).hexdigest() == item["sha256"]
