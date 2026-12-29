from collections import Counter
from contextlib import nullcontext
import hashlib
import json
import random
import re
import shutil

import pytest
import yaml

from calibration.hermes_desk.p052 import protocol as p, score, collect


def oracle(c):
    return p.gold(c.item) ^ (c.arm & 1)


def fixture(fn=oracle):
    return [(c,fn(c),48) for c in p.panel()]


def test_panel_and_task_text():
    root = score.HERE.parents[2]
    pre = yaml.safe_load((root/"prereg/PRE-5752.yaml").read_text())
    assert pre["evaluation_data_sha256"] == hashlib.sha256((score.HERE/"protocol.py").read_bytes()).hexdigest()
    cases = list(p.panel())
    assert cases == list(p.panel()) and len(set(cases)) == len(cases) == p.CALLS == 960
    assert len({json.dumps(p.payload(c)) for c in cases}) == 960
    assert Counter(p.MODELS) == {"qwen":2,"qwen3":2,"smol":2}
    for c in cases:
        parts = p.messages(c)[1]["content"].splitlines()
        instruction,task = parts if c.arm & 2 else parts[::-1]
        zero,one = re.fullmatch(r"Use (.) for 0 and (.) for 1\. Reply with one symbol only\.",instruction).groups()
        if task.startswith("Bits"):
            a,b,flag = re.match(r"Bits: (.) (.)\. Flag=(.)\.",task).groups()
            answer = a if flag=="0" else b
        else:
            answer = re.fullmatch(r"The answer bit is (.)\.",task)[1]
        assert p.parse(c.arm,(zero,one)[int(answer)],"stop") == oracle(c)
        assert p.gold(c.item) == int(answer)
        assert sorted((zero,one)) == list("AB" if c.arm & 8 else "01")


def test_isolated_decoder_and_placement():
    for c in p.panel():
        a = p.payload(c._replace(arm=c.arm & ~4))
        b = p.payload(c._replace(arm=c.arm | 4))
        assert a.pop("grammar") in ('root ::= "0" | "1"', 'root ::= "A" | "B"')
        assert a == b and b["max_tokens"] == 16
        lines = p.messages(c)[1]["content"].splitlines()
        assert p.messages(c._replace(arm=c.arm^2))[1]["content"].splitlines() == lines[::-1]
        assert oracle(c) != oracle(c._replace(arm=c.arm^1))


def test_parse():
    for text in (""," ","a","A.","Answer A","AB","0","A\nB"):
        assert p.parse(8,text,"stop") == 2
    assert p.parse(8,None,"length") == 3
    assert p.parse(8,None,"stop") == 2
    assert p.parse(9," A\n","stop") == 0
    assert p.parse(9,"B","length") == 3
    with pytest.raises(ValueError):
        p.parse(8,"A","broken")


def test_oracle_and_shortcuts():
    data,words = score.pool(fixture())
    assert len(words) == 6 and all(len(w)==160 for w in words)
    assert len(score.vector(data)) == 320
    assert data["dual"] == [[6,6,6]]*8
    for cell in data["cells"]:
        assert cell["perfect"] == cell["qualified"] == 6
        assert cell["cue_solved"] == cell["cue_switch"] == 12
    fixed,_ = score.pool(fixture(lambda c:0))
    for cell in fixed["cells"]:
        assert cell["hits"] == 24 and cell["first_symbol"] == 48
        assert cell["cue_switch"] == cell["perfect"] == cell["control_pass"] == 0
    blind,_ = score.pool(fixture(lambda c:p.gold(c.item)))
    assert blind["dual"] == [[0,0,0]]*8
    assert blind["contrasts"]["mapping"][1][7] == 384
    left,_ = score.pool(fixture(lambda c:oracle(c) if c.item<2 else p.bits(c.item)[1]^(c.arm&1)))
    assert all(s["control_pass"]==6 and s["cue_switch"]==s["perfect"]==0 for s in left["cells"])


def test_validity_only_gain():
    d,_ = score.pool(fixture(lambda c:oracle(c) if c.arm & 2 else 3))
    mat = d["contrasts"]["placement"][1]
    assert mat[2] == 384 and score.decision(mat) == (0,0,0,"inconclusive")
    assert d["cells"][0]["capped"] == 48


def test_boundary_and_reversals():
    for n,g,l,out in [(191,10,0,"inconclusive"),(192,1,0,"supports"),
                      (192,0,1,"refutes"),(384,40,40,"inconclusive")]:
        assert score.decision([384-n,0,0,0,0,g,0,l,n-g-l]) == (n,g,l,out)
    for side,verdict in [(0,"refutes"),(2,"supports")]:
        d,_ = score.pool(fixture(lambda c:oracle(c) ^ int((c.arm & 2)!=side)))
        assert score.decision(d["contrasts"]["placement"][1])[-1] == verdict


def test_invalid_panel():
    rows = fixture()
    c,a,n = rows[0]
    for bad in (rows[1:],rows[::-1],rows+rows[:1],rows[:1]+rows[:-1],
                [(c,4,n)]+rows[1:],[(c,True,n)]+rows[1:],[(c,a,True)]+rows[1:]):
        with pytest.raises(ValueError):
            score.pool(bad)


@pytest.mark.skipif(not shutil.which("lean"),reason="separate Lean job")
@pytest.mark.parametrize("seed",[None,5752])
def test_audit(seed):
    rng = random.Random(seed)
    rows = fixture() if seed is None else fixture(lambda c:oracle(c) if rng.random()<.7 else rng.randrange(4))
    assert score.release(rows) == score.pool(rows)[0]


@pytest.mark.parametrize("fail",[True,False])
def test_transport(tmp_path,monkeypatch,fail):
    monkeypatch.setattr(collect,"inference",lambda *a:nullcontext("local"))
    cases = iter(p.panel())
    def send(url,payload):
        c = next(cases)
        assert p.payload(c)==payload
        if fail:
            raise RuntimeError("private")
        content = "extra" if c.arm & 4 else p.key(c.arm)[p.gold(c.item)]
        return dict(model=p.MODELS[c.seat],choices=[dict(message=dict(content=content),finish_reason="stop")],
                    usage=dict(prompt_tokens=47,completion_tokens=1))
    monkeypatch.setattr(collect,"request",send)
    monkeypatch.setattr(score,"release",lambda rows:score.pool(rows)[0])
    if fail:
        with pytest.raises(RuntimeError):
            collect.collect(None,None,tmp_path)
        assert json.loads((tmp_path/"failure.json").read_text()) == dict(stage="request",category="RuntimeError",completed=0)
        assert not (tmp_path/"aggregate.json").exists()
    else:
        collect.collect(None,None,tmp_path)
        assert next(cases,None) is None
        assert json.loads((tmp_path/"aggregate.json").read_text()) == score.pool(
            fixture(lambda c:2 if c.arm & 4 else oracle(c)))[0]


def test_public_margins():
    from copy import deepcopy
    from calibration.hermes_desk.p052 import replay
    rng = random.Random(428)
    for fn in (oracle,lambda c:3,lambda c:0,lambda c:rng.randrange(4)):
        data,_ = score.pool(fixture(fn))
        assert sum("fits observed" in line for line in replay.claims(data)) == 8
    for patch in ({"calls":959},{"private":[]},{"tokens":True},{"dual":[]},{"cells":[]}):
        with pytest.raises(ValueError):
            list(replay.claims({**data,**patch}))
    for field in ("valid","cue_switch","perfect","first_symbol"):
        bad = deepcopy(data)
        bad["cells"][0][field] = 49
        with pytest.raises(ValueError):
            list(replay.claims(bad))
    mat = data["contrasts"]["placement"][1]
    mat[0] -= 1
    mat[1] += 1
    with pytest.raises(ValueError):
        list(replay.claims(data))


@pytest.mark.skipif(not shutil.which("lean"),reason="separate Lean job")
def test_lean_detects_false_claim(tmp_path):
    import subprocess
    from calibration.hermes_desk.p052 import replay
    source = [(score.HERE/f).read_text() for f in ("Apparatus.lean","Release.lean")]
    for i,fn in enumerate((lambda c:oracle(c)^int(not c.arm&2),
                           lambda c:oracle(c)^int(bool(c.arm&2)),
                           lambda c:oracle(c) if c.arm&2 else 2)):
        d,_ = score.pool(fixture(fn))
        source.extend(line.replace("namespace Apparatus.Release",
                                   f"namespace Example{i}\nopen Apparatus Apparatus.Release")
                      .replace("end Apparatus.Release",f"end Example{i}") for line in replay.claims(d))
    path = tmp_path/"Check.lean"
    path.write_text("\n".join(source))
    subprocess.run(["lean","-j1",str(path)],check=True,timeout=180)
    wrong = path.read_text().replace("= .supports","= .refutes")
    assert wrong != path.read_text()
    path.write_text(wrong)
    bad = subprocess.run(["lean","-j1",str(path)],capture_output=True,text=True,timeout=180)
    assert bad.returncode != 0 and "verdict" in bad.stdout and "refutes" in bad.stdout


def test_registered_release():
    from calibration.hermes_desk.p052 import replay
    root = score.HERE.parents[2]
    record = yaml.safe_load((root/"results/RES-5752.yaml").read_text())
    d = json.loads((score.HERE/"pooled.json").read_text())
    assert record["prereg"] == "PRE-5752"
    assert score.decision(d["contrasts"]["placement"][1])[-1] == record["outcome"]
    assert any("= ."+record["outcome"]+" " in line for line in replay.claims(d))
    for item in record["reproduction"]["artifacts"]:
        assert hashlib.sha256((root/item["path"]).read_bytes()).hexdigest() == item["sha256"]
