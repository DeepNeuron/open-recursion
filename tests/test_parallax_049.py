from collections import Counter
from contextlib import nullcontext
import hashlib
import json
from pathlib import Path
import random
import shutil

import pytest
import yaml

from calibration.hermes_desk.p049 import protocol as p, score, collect


def fixture(fn=p.solve):
    return [(c, fn(c), 50) for c in p.panel()]


def test_panel_and_native_order():
    pre = yaml.safe_load((score.HERE.parents[2]/"prereg/PRE-5749.yaml").read_text())
    assert pre["evaluation_data_sha256"] == hashlib.sha256(Path(p.__file__).read_bytes()).hexdigest()
    assert pre["hypothesis"] == "H-5749"
    cases = list(p.panel())
    assert cases == list(p.panel()) and len(set(cases)) == len(cases) == p.CALLS == 672
    assert len({json.dumps(p.messages(c)) for c in cases}) == 672
    assert Counter(p.MODELS) == {"qwen": 2, "qwen3": 2, "smol": 2}
    for seat in p.ORDER:
        assert [min(c.bank, 2) for c in cases if c.seat == seat] == [0]*28+[1]*28+[2]*56
    for c in cases:
        assert [m["role"] for m in p.messages(c)] == ["system", "user"]
        assert bool(p.solve(c) != p.solve(c._replace(via=1-c.via))) == (not c.sham)
        assert not (c.task == 0 and c.sham)


def test_conservation_and_no_unidentifiable_parent():
    for c in p.panel():
        ref = c._replace(bank=0)
        flip = c.bank == 3
        assert p.output(c) == (p.output(ref) ^ flip)
        assert int(p.solve(c)) == (int(p.solve(ref)) ^ (flip and c.task == 1))
        if c.task == 0:
            assert int(p.solve(c)) == int(p.output(c) != (c.x ^ flip))
            with pytest.raises(ValueError):
                p.solve(c._replace(sham=1))
        if c.task > 1:
            assert p.solve(c) != p.solve(c._replace(task=5-c.task))


def test_controls_and_missing_grounding():
    oracle = score.pool(fixture())[0]
    const = score.pool(fixture(lambda c: "0"))[0]
    rescued = score.pool(fixture(lambda c: p.solve(c) if c.bank >= 2 else "1"))[0]
    for t, task in enumerate(p.TASKS):
        n = (12,12,24)[t]
        d = oracle["tasks"][task]
        assert len(score.totals(d)) == 31
        assert d["patterns"]["1111"] == n
        assert d["checks"]["all_controls"] == (n if t else 0)
        assert d["checks"]["stable_both_directions"] == n//2
        assert const["tasks"][task]["patterns"]["0000"] == n
        assert rescued["tasks"][task]["patterns"]["0011"] == n
        assert rescued["tasks"][task]["checks"]["stable_both_directions"] == 0


def test_direction_shortcut_and_archive_polarity():
    def one_way(c):
        return p.solve(c._replace(x=0))
    d = score.pool(fixture(one_way))[0]["tasks"]["predict"]
    assert d["patterns"]["1111"] == 6 and not d["checks"]["all_both_directions"]
    def copy(c):
        return p.solve(c._replace(bank=0))
    r = score.pool(fixture(copy))[0]["tasks"]
    assert r["predict"]["patterns"]["1110"] == 12
    assert r["refute"]["patterns"]["1111"] == 24
    # Simply copying the parent bit gets some interventions right but fails controls.
    d = score.pool(fixture(lambda c: str(c.via)))[0]["tasks"]["predict"]
    assert d["patterns"]["1111"] == 0 and d["checks"]["stable_controls"] == 0


@pytest.mark.parametrize("seed", [None, 5749])
@pytest.mark.skipif(not shutil.which("lean"), reason="separate Lean replay")
def test_anonymous_lean_audit(seed):
    rng = random.Random(seed)
    rows = fixture() if seed is None else fixture(
        lambda c: p.solve(c) if rng.random() < 0.65 else str(rng.randrange(2)))
    assert score.release(rows) == score.pool(rows)[0]


def test_invalid_panel_and_usage():
    rows = fixture()
    c, a, n = rows[0]
    for bad in [rows[1:], rows+rows[:1], rows[::-1], rows[1:2]+rows[1:],
                [(c, a, True)]+rows[1:], [(c, "10", n)]+rows[1:]]:
        with pytest.raises(ValueError):
            score.pool(bad)


def test_no_private_failure_output(tmp_path, monkeypatch):
    monkeypatch.setattr(collect, "inference", lambda *a: nullcontext("local"))
    def bad(*args):
        raise RuntimeError("secret example")
    monkeypatch.setattr(collect, "request", bad)
    with pytest.raises(RuntimeError):
        collect.collect(None, None, tmp_path)
    assert json.loads((tmp_path/"failure.json").read_text()) == dict(
        stage="request", category="RuntimeError", completed=0)
    assert not (tmp_path/"aggregate.json").exists()


def test_whole_transport(tmp_path, monkeypatch):
    root = score.HERE.parents[2]
    a, b = [yaml.safe_load((root/f"prereg/PRE-{i}.yaml").read_text()) for i in (5749, 6749)]
    for field in ("evaluation_data_sha256", "metrics", "analysis_plan", "stop_conditions"):
        assert a[field] == b[field]
    cases = iter(p.panel())
    monkeypatch.setattr(collect, "inference", lambda *a: nullcontext("local"))
    def send(url, model, messages, grammar):
        c = next(cases)
        assert model == p.MODELS[c.seat] and messages == p.messages(c) and grammar == p.GRAMMAR
        return dict(model=model, choices=[dict(message=dict(content=p.solve(c)), finish_reason="stop")],
                    usage=dict(prompt_tokens=49, completion_tokens=1))
    monkeypatch.setattr(collect, "request", send)
    monkeypatch.setattr(score, "release", lambda rows: score.pool(rows)[0])
    collect.collect(None, None, tmp_path)
    assert json.loads((tmp_path/"aggregate.json").read_text()) == score.pool(fixture())[0]
    assert next(cases, None) is None


def test_decision_coverage_tie_and_zero_denominator():
    from calibration.hermes_desk.p049 import published
    data = score.pool(fixture())[0]
    assert published.decision(data) == (48, 48, "supports")
    for cell in data["tasks"].values():
        h = cell["patterns"]
        h["1100"] = h["1111"] = h["1111"]//2
    assert published.decision(data) == (48, 24, "refutes")
    h = data["tasks"]["identify"]["patterns"]
    h["1111"], h["1100"], h["0011"] = 1, 0, 11
    assert published.decision(data) == (37, 19, "inconclusive")
    none = score.pool(fixture(lambda c: "0"))[0]
    assert published.decision(none) == (0, 0, "inconclusive")


def test_release_integrity():
    from calibration.hermes_desk.p049 import published
    root = score.HERE.parents[2]
    result = yaml.safe_load((root/"results/RES-6749.yaml").read_text())
    report = json.loads((score.HERE/"pooled.json").read_text())
    n, w, outcome = published.decision(report)
    assert result["prereg"] == "PRE-6749"
    assert outcome == result["outcome"] and 0 <= w <= n <= 48
    assert any(f"= .{outcome} " in line for line in published.replay(report))
    for f in result["reproduction"]["artifacts"]:
        assert hashlib.sha256((root/f["path"]).read_bytes()).hexdigest() == f["sha256"]
    for patch in ({"calls":671}, {"tokens":True}, {"private":[]}, {"tasks":{}}):
        with pytest.raises(ValueError):
            list(published.replay({**report, **patch}))
    report["tasks"]["identify"]["patterns"]["0000"] += 1
    with pytest.raises(ValueError):
        list(published.replay(report))


@pytest.mark.skipif(not shutil.which("lean"), reason="separate Lean replay")
def test_reject_false_majority(tmp_path):
    import subprocess
    from calibration.hermes_desk.p049 import published
    data = score.pool(fixture())[0]
    claims = list(published.replay(data))
    i, = (i for i, line in enumerate(claims) if line.startswith("theorem observed "))
    assert ".supports" in claims[i]
    claims[i] = claims[i].replace(".supports", ".refutes")
    src = [(score.HERE/f).read_text() for f in ("Ground.lean", "Published.lean")]
    path = tmp_path/"False.lean"
    path.write_text("\n".join(src+claims))
    run = subprocess.run(["lean", "-j1", str(path)], capture_output=True, text=True, timeout=180)
    assert run.returncode != 0 and "outcome" in run.stdout and "refutes" in run.stdout


def test_paired_answer_identity():
    for key in score.MASKS:
        d = score.pool(fixture(lambda c: p.solve(c) if key[c.bank] == "1" else "0"))[0]
        for t, size in zip(p.TASKS, (12, 12, 24), strict=True):
            task = d["tasks"][t]
            assert task["patterns"][key] == size
            for i, bank in enumerate(p.BANKS):
                wins = sum(v for k,v in task["patterns"].items() if k[i] == "1")
                assert size + 2*wins - task["hits"][bank] == size*int(key[i])
