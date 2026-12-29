"""Offline invariants for PRE-0008, including compatibility with PRE-0006."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "calibration" / "open_weight_evidence"


@pytest.fixture(scope="module")
def modules():
    names = ("pilot", "compact", "collect", "run_compact")
    saved = {k: sys.modules.pop(k) for k in names if k in sys.modules}
    sys.path.insert(0, str(PILOT))
    try:
        import compact
        import run_compact
        yield compact, run_compact
    finally:
        sys.path.remove(str(PILOT))
        for k in names:
            sys.modules.pop(k, None)
        sys.modules.update(saved)


def test_new_bank_and_schedule(modules):
    c, _ = modules
    reg = yaml.safe_load((ROOT / "prereg/PRE-0008.yaml").read_text(encoding="utf8"))
    assert reg["evaluation_data_sha256"] == hashlib.sha256((c.ROOT / "cases.json").read_bytes()).hexdigest()
    assert not set(c.CASES).intersection(c.pilot.CASES)
    assert Counter(r["key"] for r in c.CASES.values()) == dict.fromkeys(c.pilot.VERDICTS, 4)
    for pair in c.PAIRS:
        a, b = (c.CASES[f"{pair['pair']}-{i}"] for i in (0, 1))
        assert a["claim"] == b["claim"] and a["key"] != b["key"]
        assert set(a["docs"]) == set(b["docs"]) == set("ABCD")
        changed = [k for k in a["docs"] if a["docs"][k] != b["docs"][k]]
        assert len(changed) == 1 and changed[0] in a["cite"]
    expected = {(a, n) for a in c.ARMS for n in c.CASES}
    for m in c.pilot.MODELS:
        slots = c.schedule(m)
        assert len(slots) == 48 and set(slots) == expected
        assert len({tuple(n for arm, n in slots if arm == a) for a in c.ARMS}) == 1
    assert c.schedule("4B")[::12] == c.schedule("1.7B")[::12][::-1]


def test_no_key_leakage_or_routing_by_outcome(modules):
    c, _ = modules
    guides = {g: (ROOT / "skills" / g / "SKILL.md").read_text(encoding="utf8") for g in c.pilot.GUIDES}
    assert set(c.route(r["claim"]) for r in c.CASES.values()) == set(guides)
    assert c.route("A novel claim.") == "claim-audit"
    for case in c.CASES.values():
        base = c.pilot.packet(case, "baseline")
        assert c.packet(case, "baseline") == base
        assert c.packet(case, "full") == c.pilot.packet(case, "skills")
        for arm in c.ARMS:
            text = c.packet(case, arm)
            assert text == c.packet(dict(case, cite="HIDDEN", key="HIDDEN", why="HIDDEN"), arm)
            assert text.split("<|im_start|>user")[1] == base.split("<|im_start|>user")[1]
            assert (c.COMPACT in text) == (arm == "compact")
            for name, body in guides.items():
                assert (body in text) == (arm == "full" or arm == "routed" and name == c.route(case["claim"]))


def test_local_server_modes(modules, monkeypatch):
    _, runner = modules
    calls = []

    def intercept(cmd):
        calls.append(cmd)
        raise OSError("test only")

    monkeypatch.setattr(subprocess, "Popen", intercept)
    for kwargs in ({}, {"low_memory": True}):
        with pytest.raises(OSError, match="test only"):
            with runner.server(Path("server"), Path("weights"), **kwargs):
                pytest.fail("should never launch")
    assert calls[0][-5:] == ["--no-mmap", "-ctk", "q8_0", "-ctv", "q8_0"]
    assert "6144" in calls[0] and "-fa" in calls[0]
    assert "4608" in calls[1] and "-fa" in calls[1] and calls[1].count("q8_0") == 2


def test_preflight_only_tokenizes(modules, monkeypatch):
    c, runner = modules

    def count(path, data):
        assert path == "/tokenize" and data["parse_special"] and data["add_special"]
        return {"tokens": [1] * (100 + (extra if c.COMPACT in data["content"] else 0))}

    monkeypatch.setattr(runner, "call", count)
    extra = 500
    runner.check_budget()
    extra = 501
    with pytest.raises(ValueError, match="budget"):
        runner.check_budget()


def test_live_requires_opt_in(tmp_path):
    out = tmp_path / "ledger.jsonl"
    r = subprocess.run([sys.executable, PILOT / "run_compact.py", "4B", "server", "weights", out],
                       capture_output=True)
    assert r.returncode == 2 and b"--live" in r.stderr and not out.exists()


def test_decision_and_ledger_integrity(modules):
    c, _ = modules
    rows = []
    for m in c.pilot.MODELS:
        for arm, name in c.schedule(m):
            case = c.CASES[name]
            answer = dict(verdict=case["key"], cite=list(case["cite"]), next="Check the source.")
            rows.append(dict(model=m, arm=arm, case=name, truncated=False, stop="eos",
                             output=json.dumps(answer), input_tokens=600 if arm == "compact" else 100,
                             prefill_tokens=80, output_tokens=38,
                             prompt_sha256=c.pilot.fingerprint(c.packet(case, arm))))
    perfect = c.summarize(rows, check_prompts=True)
    assert perfect["outcome"] == "inconclusive"
    assert perfect["pooled"]["compact"]["twins"] == 12
    for i, expected in ((12, "supports"), (24, "refutes"), (36, "inconclusive")):
        changed = rows.copy()
        changed[i] = dict(changed[i], stop="limit")
        assert c.summarize(changed)["outcome"] == expected
    for bad in (rows[1:], rows[::-1], rows + rows[:1], [rows[1]] + rows[1:]):
        with pytest.raises(ValueError):
            c.summarize(bad)
    for change in (dict(input_tokens=601), dict(error="timeout"), dict(prompt_sha256="other"),
                   dict(truncated=True), dict(prefill_tokens=800), dict(output_tokens=-1)):
        changed = rows.copy()
        changed[24] = rows[24] | change
        with pytest.raises(ValueError):
            c.summarize(changed, check_prompts=True)


def test_interrupted_collection_stays_separate(modules):
    c, _ = modules
    record = yaml.safe_load((ROOT / "results/RES-0004.yaml").read_text(encoding="utf8"))
    assert record["outcome"] == "failed-execution"
    ledger = (c.ROOT / "interrupted.jsonl").read_text(encoding="utf8").splitlines()
    rows = [json.loads(line) for line in ledger]
    assert [(r["arm"], r["case"]) for r in rows] == c.schedule("4B")[:13]
    assert rows[-1]["error"] == "RemoteDisconnected"
    with pytest.raises(ValueError):
        c.summarize(rows)


def test_restart_only_repeats_an_unanswered_request(modules, monkeypatch, tmp_path):
    from contextlib import nullcontext
    from http.client import RemoteDisconnected

    c, run = modules
    out = tmp_path / "responses"
    weights = tmp_path / "stub"
    weights.write_bytes(b"test")
    monkeypatch.setitem(c.pilot.MODELS, "4B", hashlib.sha256(b"test").hexdigest())
    monkeypatch.setattr(sys, "argv", ["run_compact.py", "--live", "4B", "stub", str(weights), str(out)])
    monkeypatch.setattr(run, "server", lambda *a, **kw: nullcontext())
    monkeypatch.setattr(run, "check_budget", lambda: None)
    slots = c.schedule("4B")
    seen = []

    def trial(model, arm, name):
        seen.append((arm, name))
        if len(seen) == 2:
            raise RemoteDisconnected()
        return dict(truncated=False, output="malformed", slot=[arm, name])

    monkeypatch.setattr(run, "trial", trial)
    run.main()
    assert seen == slots[:2] + slots[1:]
    assert [tuple(json.loads(r)["slot"]) for r in out.read_text().splitlines()] == slots
    assert json.loads((tmp_path / "responses.errors").read_text())["case"] == slots[1][1]
    with pytest.raises(FileExistsError):
        run.main()


def test_published_ledger(modules):
    c, _ = modules
    record = yaml.safe_load((ROOT / "results/RES-0005.yaml").read_text(encoding="utf8"))
    for artifact in record["reproduction"]["artifacts"]:
        assert hashlib.sha256((ROOT / artifact["path"]).read_bytes()).hexdigest() == artifact["sha256"]
    ledger = (c.ROOT / "trials.jsonl").read_text(encoding="utf8").splitlines()
    replay = c.summarize([json.loads(line) for line in ledger])
    assert replay["outcome"] == record["outcome"] == "inconclusive"
    assert [replay["pooled"][a]["joint"] for a in c.ARMS] == [1, 1, 1, 2]
    assert replay["pooled"]["full"]["compact_wins_losses_ties"] == [1, 1, 22]
    assert replay["pooled"]["compact"]["max_added_tokens"] == 293
