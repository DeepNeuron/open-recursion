import hashlib
import json
import shutil
from pathlib import Path

import pytest
import yaml

from calibration.hermes_desk.p047.teachback import panel as p
from calibration.hermes_desk.p047.teachback.collect import audit


def fake():
    calls = []
    def ask(model, messages, grammar):
        calls.append((model, messages, grammar))
        if grammar:
            return "ED"
        return "Before" if len(messages) == 2 else "After"
    cards, rows = p.run(ask)
    assert len(calls) == 210 == p.CALLS
    for j in range(0, 18, 3):
        assert calls[j] == calls[j+2] and len(calls[j+1][1]) == 4
    assert all(len(m) == 2 for _, m, _ in calls[18:])
    return cards, rows


def test_panel():
    for i in range(6):
        assert p.MODELS[i] != p.MODELS[p.student(i)]
        assert sorted(map(p.target, p.cases(i))) == sorted(p.ANSWERS)
    assert p.clean("<think>hidden</think> final ") == "final"
    assert not p.clean("<think>unfinished")
    cards, rows = fake()
    data, _ = p.margins(cards, rows)
    assert data["repeat_drift"] == data["blank"] == 0
    assert data["changed"] == 6
    assert all(c == dict(pairs=6, exact=12, flips=0) for c in data["arms"].values())
    assert "After" not in json.dumps(data)
    for bad in (rows[:-1], rows[::-1], rows+rows[:1]):
        with pytest.raises(ValueError):
            p.margins(cards, bad)


@pytest.mark.skipif(not shutil.which("lean"), reason="pinned Lean in collection")
def test_private_counts():
    cards, rows = fake()
    for c, r in rows:
        r["retained"] = (p.target(c),)*2
        r["none"] = ("ED", "EE")
    data = audit(cards, rows)
    assert data["gain"] == 18 and data["loss"] == 0
    assert data["arms"]["retained"]["pairs"] == data["arms"]["none"]["flips"] == 24


def test_teach_registration():
    src = Path(p.__file__)
    pre = yaml.safe_load((src.parents[4]/"prereg/PRE-5747.yaml").read_text())
    assert hashlib.sha256(src.read_bytes()).hexdigest() == pre["evaluation_data_sha256"]


def test_transport_and_failure(tmp_path, monkeypatch):
    import contextlib
    from calibration.hermes_desk.p047.teachback import collect as c
    monkeypatch.setattr(c, "inference", lambda *a: contextlib.nullcontext("local"))
    def offline(*args):
        raise RuntimeError("hidden example")
    monkeypatch.setattr(c, "request", offline)
    with pytest.raises(RuntimeError):
        c.collect(None, None, tmp_path)
    assert json.loads((tmp_path/"failure.json").read_text()) == dict(
        completed=0, stage="teacher", category="RuntimeError")
    def answer(url, model, messages, grammar):
        return dict(model=model, choices=[dict(finish_reason="stop",
                    message=dict(content="DE" if grammar else "hidden example"))],
                    usage=dict(prompt_tokens=20, completion_tokens=2))
    monkeypatch.setattr(c, "request", answer)
    monkeypatch.setattr(c, "audit", lambda a, b: p.margins(a, b)[0])
    c.collect(None, None, tmp_path)
    public = (tmp_path/"aggregate.json").read_text()
    assert "hidden" not in public and json.loads(public)["calls"] == 210
    assert len(json.loads((tmp_path/"cards.json").read_text())) == 6
    pre = yaml.safe_load((Path(p.__file__).parents[4]/"prereg/PRE-6747.yaml").read_text())
    assert hashlib.sha256(Path(p.__file__).read_bytes()).hexdigest() == pre["evaluation_data_sha256"]


def test_published():
    from calibration.hermes_desk.p047.teachback.published import replay
    folder = Path(p.__file__).parent
    data = json.loads((folder/"pooled.json").read_text())
    root = folder.parents[3]
    result = yaml.safe_load((root/"results/RES-6747.yaml").read_text())
    verdict = list(replay(data))[-2]
    assert result["prereg"] == "PRE-6747"
    assert result["outcome"] == ("supports" if "= true " in verdict else "refutes")
    for item in result["reproduction"]["artifacts"]:
        assert hashlib.sha256((root/item["path"]).read_bytes()).hexdigest() == item["sha256"]
    for patch in ({"calls": 209}, {"gain": data["gain"]+1}, {"lessons": []},
                  {"changed": True}, {"tokens": 0}):
        with pytest.raises(ValueError):
            list(replay({**data, **patch}))
