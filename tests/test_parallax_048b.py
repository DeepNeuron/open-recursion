from collections import Counter
from contextlib import nullcontext
import hashlib
import json
from pathlib import Path
import random
import shutil

import pytest
import yaml

from calibration.hermes_desk.p048b import protocol as p, score, collect


def fixtures(model=p.solve):
    return [(c, model(c), 40) for c in p.panel()]


def test_frozen():
    root = score.HERE.parents[2]
    pre = yaml.safe_load((root/"prereg/PRE-5748.yaml").read_text())
    assert pre["evaluation_data_sha256"] == hashlib.sha256(Path(p.__file__).read_bytes()).hexdigest()
    assert pre["hypothesis"] == "H-5748"
    assert Counter(p.MODELS) == {"qwen": 2, "qwen3": 2, "smol": 2}
    assert len(set(p.panel())) == p.CALLS == 288
    assert list(p.panel()) == list(p.panel())


def test_factorial_and_two_word_bound():
    for i in range(6):
        for k in range(3):
            cases = [c for c in p.panel() if c.seat == i and c.bank == k]
            assert Counter(map(p.solve, cases)) == {w: 2 for w in p.ANSWERS}
            for v in (0, 1):
                hist = Counter(p.solve(c) for c in cases if c.via == v)
                assert sum(sorted(hist.values())[-2:]) == 4


def test_causal_twins_and_counterbalanced_micropatterns():
    for c in p.panel():
        a, b = (p.solve(c, v) for v in (0, 1))
        assert a[0] != b[0]
        assert (a[1] != b[1]) == (c.u != c.b)
        assert (a[2] != b[2]) == (c.u == c.b)
        assert len(p.messages(c)) == 2
        x, y = (p.messages(c._replace(via=v))[1]["content"] for v in (0, 1))
        assert x.replace("only switch.", "only relay.") == y and x != y
        for bank in range(3):
            assert score.normalize(bank, p.solve(c._replace(bank=bank))) == p.solve(c._replace(bank=0))
        if c.bank:
            for t in (False, True):
                assert p.force(c, t) == p.force(c._replace(seat=c.seat ^ 1), not t)
                assert (any if c.bank == 1 else all)(p.force(c, t)) == bool(c.b)


def test_wrong_graph_is_consistent_and_wrong():
    r, _ = score.pool(fixtures(lambda c: p.solve(c, 1-c.via)))
    assert r["joint"] == dict(consistent=96, correct=0, complete=0,
                               cf_informative=0, test_informative=0)
    for cell in r["banks"].values():
        assert cell["coherent"] == 96
        assert cell["twins"] == 0 and cell["reversed"] == 48
        assert cell["counterfactual"] == cell["falsifier"] == 48


def test_inversion_and_item_failures():
    perfect, _ = score.pool(fixtures())
    assert perfect["joint"]["complete"] == 48
    copied, _ = score.pool(fixtures(lambda c: p.solve(c._replace(bank=0))))
    assert copied["banks"]["water"]["twins"] == 48
    assert copied["banks"]["archive"]["exact"] == copied["joint"]["complete"] == 0
    assert copied["banks"]["archive"]["counterfactual"] == 0
    assert not score.pool(fixtures(lambda c: "101"))[0]["joint"]["complete"]
    rows = fixtures()
    c, a, n = rows[0]
    for wrong in (rows[1:], rows+rows[:1], rows[::-1], [rows[1]]+rows[1:],
                  [(c, "XYZ", n)]+rows[1:], [(c, a, True)]+rows[1:]):
        with pytest.raises(ValueError):
            score.pool(wrong)


@pytest.mark.skipif(not shutil.which("lean"), reason="separate Lean replay")
@pytest.mark.parametrize("mode", ["oracle", "mixed"])
def test_private_rescore(mode):
    rng = random.Random(5748)
    rows = fixtures() if mode == "oracle" else fixtures(lambda c: rng.choice(p.ANSWERS))
    assert score.release(rows) == score.pool(rows)[0]


def test_no_partial_release(monkeypatch, tmp_path):
    monkeypatch.setattr(collect, "inference", lambda *a: nullcontext("local"))
    def stop(*args):
        raise RuntimeError("private text")
    monkeypatch.setattr(collect, "request", stop)
    with pytest.raises(RuntimeError):
        collect.collect(None, None, tmp_path)
    assert not (tmp_path/"aggregate.json").exists()
    assert json.loads((tmp_path/"failure.json").read_text()) == dict(
        stage="request", category="RuntimeError", completed=0)


def test_public_release_and_decision():
    from calibration.hermes_desk.p048b import published
    root = score.HERE.parents[2]
    report = json.loads((score.HERE/"pooled.json").read_text())
    rec = yaml.safe_load((root/"results/RES-5748.yaml").read_text())
    assert rec["prereg"] == "PRE-5748"
    j = report["joint"]
    assert j["complete"] == j["cf_informative"] + j["test_informative"]
    supported = min(j["cf_informative"], j["test_informative"]) > 12
    assert rec["outcome"] == ("supports" if supported else "refutes")
    assert f" = {str(supported).lower()} " in list(published.replay(report))[-2]
    assert len(list(published.manifest())) == p.CALLS
    for a in rec["reproduction"]["artifacts"]:
        assert hashlib.sha256((root/a["path"]).read_bytes()).hexdigest() == a["sha256"]
    for wrong in ({"calls": 287}, {"tokens": True}, {"rows": []},
                  {"joint": dict(j, consistent=-1)}, {"banks": {"circuit": {}}}):
        with pytest.raises(ValueError):
            list(published.replay({**report, **wrong}))


@pytest.mark.skipif(not shutil.which("lean"), reason="separate Lean replay")
def test_lean_rejects_false_verdict(tmp_path):
    import subprocess
    from calibration.hermes_desk.p048b import published
    data = score.pool(fixtures())[0]
    src = [(score.HERE/name).read_text() for name in ("Transfer.lean", "Published.lean")]
    claims = list(published.replay(data))
    assert " = true " in claims[-2]
    claims[-2] = claims[-2].replace(" = true ", " = false ")
    path = tmp_path/"Wrong.lean"
    path.write_text("\n".join(src+claims))
    run = subprocess.run(["lean", "-j1", str(path)], text=True, capture_output=True, timeout=180)
    assert run.returncode != 0 and "decide" in run.stdout and "passes result" in run.stdout
