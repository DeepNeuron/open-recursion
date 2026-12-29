"""Offline adapter, public development trace and viewer contracts."""
import json
import socket
from pathlib import Path

import pytest

from calibration.game_agents import replay
from calibration.game_agents.eval.score import score
from calibration.game_agents.player import play, Limits
from calibration.game_agents.qwen import adapter
from calibration.game_agents.qwen.demo import RecordedWorld, demo


def tape():
    return replay.load(adapter.ROOT / "demo.json")


def test_profile_is_frozen(monkeypatch, tmp_path):
    p = adapter.profile()
    assert p["revision"] == p["tokenizer_revision"] == "1cfa9a7208912126459214e8b04321603b3df60c"
    assert p["model"] == "Qwen/Qwen3-4B" and not p["live_inference"]
    assert len(p["sha256"]) == 4
    p["decoding"]["temperature"] = 0.8
    (tmp_path / "profile.json").write_text(json.dumps(p))
    monkeypatch.setattr(adapter, "ROOT", tmp_path)
    with pytest.raises(ValueError, match="profile drift"):
        adapter.profile()


def test_missing_or_modified_shard(tmp_path):
    with pytest.raises(ValueError, match="missing"):
        adapter.verify_files(tmp_path)
    (tmp_path / "model-00001-of-00003.safetensors").write_bytes(b"wrong")
    with pytest.raises(ValueError, match="drift"):
        adapter.verify_files(tmp_path)


def test_request_budget():
    body = adapter.request("test", 240, 1000)
    assert body["messages"] == [{"role": "user", "content": "test"}]
    assert body["temperature"] == 0 and body["seed"] == 0
    assert not body["stream"] and not body["chat_template_kwargs"]["enable_thinking"]
    assert body["max_tokens"] == 128
    assert adapter.request("test", 900, 902)["max_tokens"] == 2
    assert adapter.request("test", 8191, 9000)["max_tokens"] == 1
    with pytest.raises(OverflowError):
        adapter.request("test", 20, 20)
    with pytest.raises(ValueError):
        adapter.request("test", True, 100)


@pytest.mark.parametrize("bad", ["model", "stop", "choices", "tools", "missing", "count", "bool", "budget"])
def test_response_rejected(bad):
    row = tape()["tape"][0]
    before = row["prompt_tokens"]
    res = row["response"]
    if bad == "model":
        res["model"] = "other"
    elif bad == "stop":
        res["choices"][0]["finish_reason"] = "length"
    elif bad == "choices":
        res["choices"] *= 2
    elif bad == "tools":
        res["choices"][0]["message"]["tool_calls"] = [{}]
    elif bad == "missing":
        del res["usage"]
    elif bad == "count":
        res["usage"]["total_tokens"] += 1
    elif bad == "bool":
        res["usage"]["completion_tokens"] = True
    remaining = before + 1 if bad == "budget" else 1000
    with pytest.raises(ValueError):
        adapter.decode(adapter.request("test", before, remaining), res, before)


def test_no_live_fallback(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("network attempt")
    monkeypatch.setenv("OPENAI_BASE_URL", "http://invalid.test")
    monkeypatch.setenv("CRAFTAX_ALLOW_LIVE", "1")
    monkeypatch.setattr(socket, "socket", forbidden)
    log = demo()
    assert log["client"] == "qwen3-4b/synthetic-replay"
    assert log["adapter"]["synthetic"] and log["cost_usd"] == 0
    assert (log["calls"], log["steps"], log["stop"]) == (8, 32, "step_cap")
    assert score(log)["ids"] == [4]
    assert sum(r["prompt_tokens"] + r["completion_tokens"]
               for r in log["adapter"]["receipts"]) == log["tokens"]
    with pytest.raises(ValueError, match="no saved"):
        adapter.FrozenQwen([]).reply("new", 1024)
    with pytest.raises(ValueError, match="differs"):
        adapter.FrozenQwen(tape()["tape"]).reply("different prompt", 1024)
    with pytest.raises(TypeError):
        adapter.FrozenQwen(forbidden)


def test_unchanged_player_loop():
    data = tape()
    log = play(RecordedWorld(data), 17, Limits(tokens=1), adapter.FrozenQwen(data["tape"]))
    assert log["stop"] == "token_cap" and log["steps"] == 0
    data["tape"][0]["response"]["choices"][0]["message"]["content"] = '["FAKE"]'
    log = play(RecordedWorld(data), 17, Limits(repairs=0), adapter.FrozenQwen(data["tape"]))
    assert log["stop"] == "malformed" and log["steps"] == 0


def test_world_divergence():
    env = RecordedWorld(tape())
    with pytest.raises(ValueError):
        env.reset(9)
    env.reset(17)
    with pytest.raises(ValueError):
        env.step("NOOP")


def test_examples():
    wood, synthetic = replay.examples()
    a, b = map(replay.summarize, [wood, synthetic])
    assert a["first"] == {0: 13} and b["first"] == {4: 12}
    assert a["frames"][12]["count"] == 0
    assert a["frames"][13]["action"] == "DO"
    assert a["frames"][13]["new"] == [0] and a["frames"][14]["new"] == []
    for e, original in [(a, wood), (b, synthetic)]:
        assert e["score"] == score(original)
        assert e["frames"][-1]["reward"] == e["score"]["reward"]
        assert e["frames"][-1]["count"] == e["score"]["unique"]
    assert replay.summarize(replay.load(replay.ROOT / "fixtures/wood.json"))["first"] == a["first"]


def test_index_is_by_id():
    names = replay.load(replay.VIEW / "achievements.json")
    assert len(set(names)) == len(names) == 67
    assert names[49] == "DEFEAT_NECROMANCER" and names[54] == "COLLECT_SAPPHIRE"


def test_full_enum_if_installed():
    pytest.importorskip("craftax")
    from craftax.craftax.constants import Achievement, Action
    assert replay.load(replay.VIEW / "achievements.json") == [Achievement(i).name for i in range(67)]
    assert tape()["actions"] == [Action(i).name for i in range(43)]


def test_redaction_and_escaping():
    log = demo()
    log["events"][1]["prompt"] = "PRIVATE_TEXT"
    log["events"][2]["response"] = "PRIVATE_ANSWER"
    log["events"][0]["frame"]["glyphs"] = "</script><script>alert(1)</script>"
    html = replay.render([log])
    assert "PRIVATE_TEXT" not in html and "PRIVATE_ANSWER" not in html
    assert "<script>alert(1)" not in html and r"\u003c/script>" in html
    assert "connect-src 'none'" in html
    assert "synthetic" in html


@pytest.mark.parametrize("case", ["seed", "client", "calls", "profile", "action", "missing_frame"])
def test_reject_unexpected_trace(case):
    log = demo()
    if case == "seed":
        log["seed"] = 9999
    elif case == "client":
        log["client"] = "live"
    elif case == "calls":
        log["calls"] -= 1
    elif case == "profile":
        log["adapter"]["profile_sha256"] = "changed"
    elif case == "action":
        log["events"][3]["action"] = "INVALID"
    else:
        log["events"].pop()
    with pytest.raises(ValueError):
        replay.render([log])


def test_failures_survive():
    log = play(RecordedWorld(tape()), 29)
    assert log["stop"] == "crash"
    result = replay.summarize(log)
    assert not result["frames"] and result["errors"] == 1 and result["score"]["failed"]
    assert replay.render([log])


def test_preview_without_scripting():
    html = replay.render(replay.examples())
    static = html.split('<script id="data"')[0]
    assert static.count('class="board"') == 66
    assert static.count('class="position"') == 66
    assert 'aria-label="Step 13" checked' in static
    assert 'aria-label="Step 12" checked' in static
    assert 'id="interactive" hidden' in static
    assert 'Collect Wood' in static and 'Collect Drink' in static
    assert 'synthetic' in static
