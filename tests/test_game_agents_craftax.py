"""No paid clients. Optional Craftax integration test uses public dev seeds only."""
import json
from pathlib import Path
import shutil
import sys
import pytest
from calibration.game_agents import improver, integrity
from calibration.game_agents.curriculum import choose, ROOT, TASKS, TRANSFER, PROTOCOL
from calibration.game_agents.env_adapter import Craftax
from calibration.game_agents.eval.score import score
from calibration.game_agents.gate import compare, commitment, verify_reveal
from calibration.game_agents.oracle import Frame, success
from calibration.game_agents.player import play, Limits, Mock
from calibration.game_agents.retrieval import retrieve
from calibration.game_agents.sandbox import run_fixture

PIN = "d22df29198db9e7e7c57db4dd7d733b074b4c8d13788e5281134ac1517760649"


def frame(*ids, floor=0, done=False):
    return Frame("map", tuple(i in ids for i in range(67)), floor, 0., done)


class Fake:
    actions = ("UP", "RIGHT", "DO")

    def reset(self, seed):
        self.t = 0
        return frame()

    def step(self, action):
        self.t += 1
        return frame(0, done=self.t == 6)


def test_offline_handcount():
    log = json.loads((ROOT / "fixtures/wood.json").read_text())
    # Obtained wood on action 13. The same bit stays high through action 32.
    frames = [e["frame"] for e in log["events"] if "frame" in e]
    assert [i for i, f in enumerate(frames) if f["flags"][0]] == list(range(13, 33))
    assert score(log)["ids"] == [0]
    assert score(log)["unique"] == 1


def test_craftax_replay():
    pytest.importorskip("craftax")
    env = Craftax()
    first = play(env, 71)
    assert first == play(env, 71)
    assert first["steps"] == 32 and score(first)["ids"] == [0]
    assert "Legend:" in first["events"][0]["frame"]["glyphs"]
    assert "Achievements: 1/67" in first["events"][-1]["frame"]["glyphs"]


def test_oracle():
    assert success(frame(49), "flag:49")
    assert success(frame(floor=2), "floor:1")
    with pytest.raises(ValueError):
        success(frame(), "flag:-1")
    with pytest.raises(ValueError):
        Frame("fake", (True,), 0, 0., False)


def test_mock():
    rows = []
    log = play(Fake(), 5, client=Mock(), emit=rows.append)
    assert log["stop"] == "terminal" and log["steps"] == 6
    assert log["calls"] == 2 and log["cost_usd"] == 0 and log["tokens"] > 0
    assert rows == log["events"]
    for key, total in dict(prompt=2, response=2, action=6, frame=7).items():
        assert sum(key in r for r in rows) == total


@pytest.mark.parametrize("limits,stop,steps", [
    (Limits(calls=1), "call_cap", 4), (Limits(tokens=1), "token_cap", 0),
    (Limits(steps=4), "step_cap", 4), (Limits(steps=0), "step_cap", 0)])
def test_caps(limits, stop, steps):
    log = play(Fake(), 3, limits, client=Mock())
    assert (log["stop"], log["steps"]) == (stop, steps)
    assert log["tokens"] <= limits.tokens and log["calls"] <= limits.calls


def test_failure_policy_and_repair():
    class Bad(Mock):
        def reply(self, prompt, remaining_tokens):
            return '["FAKE"]', 1
    log = play(Fake(), 1, client=Bad())
    assert log["calls"] == 2 and log["stop"] == "malformed"
    assert score(log)["unique"] == 0
    assert "Previous answer invalid" in [x["prompt"] for x in log["events"] if "prompt" in x][-1]

    class Interrupted(Fake):
        def step(self, action):
            if self.t == 1:
                raise TimeoutError()
            return super().step(action)
    failed = play(Interrupted(), 1)
    assert failed["stop"] == "timeout" and score(failed)["ids"] == [0]


@pytest.mark.parametrize("sign,outcome", [(1,"supporting"), (-1,"refuting"), (0,"inconclusive")])
def test_paired(sign, outcome):
    arms = [[play(Fake(), i) for i in (1, 2)] for _ in range(2)]
    for i, log in enumerate(arms[1]):
        if sign == 1 or (sign == 0 and not i):
            log["events"][-1]["frame"] = frame(0, 6, done=True).record()
        else:
            for event in log["events"]:
                if "frame" in event:
                    event["frame"] = frame(done=event["frame"]["done"]).record()
    result = compare([1, 2], *arms)
    assert result["outcome"] == outcome and result["mean"] == sign
    assert not result["adoption_enabled"]
    with pytest.raises(ValueError):
        compare([1, 2], arms[0], arms[1][:-1])
    arms[0][0]["limits"]["calls"] += 1
    with pytest.raises(ValueError):
        compare([1, 2], *arms)


def test_custody():
    # Artificial vectors, never study seeds.
    a, b = (list(range(200, 216)), bytes(32)), (list(range(300, 332)), bytes(33))
    pins = {"gate": commitment("gate", *a), "final": commitment("final", *b)}
    verify_reveal(a, b, pins)
    with pytest.raises(ValueError):
        verify_reveal(a, (b[0], bytes(32)), pins)
    for bad in (17, 200):
        b[0][0] = bad
        pins["final"] = commitment("final", *b)
        with pytest.raises(ValueError):
            verify_reveal(a, b, pins)


def test_curriculum():
    assert not set(TASKS) & set(TRANSFER)
    assert choose(frame(), {TASKS[0]: 2}) == TASKS[1]
    assert choose(frame(), {TASKS[0]: 2}, fixed=True) == TASKS[0]
    assert choose(frame(*range(67), floor=8), {}) is None


def test_retrieval():
    docs = [{"id": i, "description": "wood table"} for i in ("b", "a")]
    assert [d["id"] for d in retrieve("WOOD", docs)] == ["a", "b"]
    assert retrieve("gem", docs) == []


@pytest.mark.skipif(sys.platform != "linux", reason="requires Linux seccomp")
def test_isolated_fixture():
    item = json.loads((ROOT / "skill_library/manifest.json").read_text())[0]
    source = integrity.fixture_source(item)
    assert run_fixture(source, "tree", ["UP","DO","LEFT"]) == ["UP","DO"]
    assert run_fixture(source, "water", ["UP","DO","LEFT"]) == ["LEFT"]


@pytest.mark.parametrize("source", ["import socket", "open('x','w')", "eval('0')",
    "exec('pass')", "__import__('socket').socket()", "['UNKNOWN']",
    "['UP'] if 'tree' in obs else open('x')"])
def test_untrusted(source):
    with pytest.raises(ValueError):
        run_fixture("def skill(obs):\n    return " + source, "tree", ["UP"])


def test_drift(tmp_path):
    integrity.check(PIN)
    clone = tmp_path / "copy"
    shutil.copytree(ROOT, clone, ignore=shutil.ignore_patterns("runs"))
    (clone / "oracle.py").write_text("changed")
    with pytest.raises(ValueError, match="hash drift"):
        integrity.check(PIN, clone)


def test_staging(tmp_path, monkeypatch):
    monkeypatch.setattr(improver, "ROOT", tmp_path)
    with pytest.raises(ValueError):
        improver.stage("rewrite", "anything", "oracle")
    assert len(improver.stage("prediction", "inert")) == 64
    with pytest.raises(FileExistsError):
        improver.stage("again", "another")
    assert not (tmp_path / "generations").exists()
    assert not PROTOCOL["study_enabled"] and not PROTOCOL["adoption_enabled"]
    assert PROTOCOL["spend_cap_usd"] == 0
