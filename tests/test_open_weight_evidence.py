"""Offline checks for PRE-0006. No server, model or network needed."""

import hashlib
import json
from collections import Counter
from pathlib import Path
import subprocess
import sys

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "calibration" / "open_weight_evidence"


@pytest.fixture(scope="module")
def modules():
    names = ("pilot", "report")
    saved = {k: sys.modules.pop(k) for k in names if k in sys.modules}
    sys.path.insert(0, str(PILOT))
    try:
        import pilot
        import report
        yield pilot, report
    finally:
        sys.path.remove(str(PILOT))
        for k in names:
            sys.modules.pop(k, None)
        sys.modules.update(saved)


def test_registration_and_counterfactuals(modules):
    b, _ = modules
    reg = yaml.safe_load((ROOT / "prereg" / "PRE-0006.yaml").read_text(encoding="utf8"))
    assert reg["evaluation_data_sha256"] == hashlib.sha256((PILOT / "cases.json").read_bytes()).hexdigest()
    assert Counter(c["key"] for c in b.CASES.values()) == dict.fromkeys(b.VERDICTS, 4)
    for pair in b.PAIRS:
        a, c = (b.CASES[f"{pair['pair']}-{i}"] for i in (0, 1))
        assert a["claim"] == c["claim"] and a["key"] != c["key"]
        assert set(a["docs"]) == set(c["docs"]) == set("ABCD")
        changed = [k for k in a["docs"] if a["docs"][k] != c["docs"][k]]
        assert len(changed) == 1 and changed[0] in a["cite"]
        assert len(set(a["cite"])) == len(a["cite"]) >= 2
    for model in b.MODELS:
        slots = b.schedule(model)
        assert len(slots) == 24
        assert set(slots) == {(arm, n) for arm in b.ARMS for n in b.CASES}
    assert b.schedule("4B")[0][0] != b.schedule("1.7B")[0][0]


def test_prompt_isolation_and_complete_guides(modules):
    b, _ = modules
    guides = [(ROOT / "skills" / guide / "SKILL.md").read_text(encoding="utf8") for guide in b.GUIDES]
    assert len(set(guides)) == 5
    for case in b.CASES.values():
        baseline, guided = [b.packet(case, arm) for arm in b.ARMS]
        assert all(g in guided and g not in baseline for g in guides)
        assert baseline.split("<|im_start|>user")[1] == guided.split("<|im_start|>user")[1]
        for arm in b.ARMS:
            p = b.packet(case, arm)
            assert p == b.packet(dict(case, key="secret", cite="secret", why="secret"), arm)
            assert all(p.count(doc) == 1 for doc in case["docs"].values())


def test_arithmetic_thresholds(modules):
    b, _ = modules
    for index, total in enumerate((120, 125)):
        # Compare 108 / total against (75 / 100) * (120 / 100) exactly.
        meets = 108 * 100 * 100 >= total * 75 * 120
        assert b.CASES[f"gain-{index}"]["key"] == ("supported" if meets else "contradicted")
    for index, known in enumerate((78, 79)):
        possible = known + (100 - 89) >= 90
        assert b.CASES[f"bounds-{index}"]["key"] == ("unresolved" if possible else "contradicted")


def answer(verdict, cite):
    return dict(output=json.dumps(dict(verdict=verdict, cite=list(cite), next="Inspect source.")),
                truncated=False, stop="eos")


def test_no_credit_for_guessing_or_blanket_citations(modules):
    b, _ = modules
    case = b.CASES["retry-0"]
    assert b.score(case, answer("contradicted", "DA")) == (True, True, True)
    assert b.score(case, answer("supported", "AD")) == (False, True, False)
    for cite in ("", "D", "AAD", "BC", "ABCD"):
        assert b.score(case, answer("contradicted", cite)) == (True, False, False)
    for override in (dict(output="x"), dict(output="[]"), dict(stop="limit"), dict(truncated=True)):
        assert not any(b.score(case, answer("contradicted", "AD") | override))


def test_matched_scoring_and_rejected_ledgers(modules):
    b, report = modules
    rows = [dict(model=m, arm=a, case=n, input_tokens=120, output_tokens=32,
                 prefill_tokens=110, prompt_sha256=b.fingerprint(b.packet(b.CASES[n], a)))
            | answer(b.CASES[n]["key"], b.CASES[n]["cite"])
            for m in b.MODELS for a, n in b.schedule(m)]
    perfect = report.summarize(rows, check_prompts=True)
    assert perfect["outcome"] == "inconclusive"
    assert perfect["4B"]["skills"]["twins"] == 6
    for i, expected in ((0, "supports"), (12, "refutes")):
        changed = rows.copy()
        changed[i] = dict(changed[i], stop="limit")
        assert report.summarize(changed)["outcome"] == expected
    for bad in (rows[:-1], rows + rows[:1], rows[::-1], [rows[1]] + rows[1:]):
        with pytest.raises(ValueError):
            report.summarize(bad)
    for override in (dict(error="timeout"), dict(truncated=True), dict(prompt_sha256="wrong"),
                     dict(output_tokens=-1), dict(input_tokens=6144)):
        with pytest.raises(ValueError):
            report.summarize([rows[0] | override] + rows[1:], check_prompts=True)


def test_live_requires_opt_in(tmp_path):
    out = tmp_path / "observations.jsonl"
    proc = subprocess.run([sys.executable, PILOT / "collect.py", "4B", "server", "weights", out],
                          capture_output=True)
    assert proc.returncode == 2 and b"--live" in proc.stderr and not out.exists()


def test_post_hoc_extra_citation_check():
    proc = subprocess.run([sys.executable, PILOT / "diagnose.py"],
                          check=True, capture_output=True, text=True)
    counts = json.loads(proc.stdout)
    for group in counts.values():
        relaxed = group.pop("correct_with_all_required")
        assert sum(group.values()) == 12
        assert 0 <= relaxed <= 12
    assert counts["4B skills"] == {"extra_only": 5, "missing_only": 6, "missing_and_extra": 1}


def test_published_run(modules):
    _, report = modules
    rows = [json.loads(line) for line in (PILOT / "trials.jsonl").read_text(encoding="utf8").splitlines()]
    results = report.summarize(rows)
    record = yaml.safe_load((ROOT / "results" / "RES-0003.yaml").read_text(encoding="utf8"))
    for artifact in record["reproduction"]["artifacts"]:
        assert hashlib.sha256((ROOT / artifact["path"]).read_bytes()).hexdigest() == artifact["sha256"]
    assert results["outcome"] == record["outcome"] == "refutes"
    assert results["joint"] == {"baseline": 4, "skills": 1}
    for model, expected in (("4B", (3, 0)), ("1.7B", (1, 1))):
        assert tuple(results[model][a]["joint"] for a in ("baseline", "skills")) == expected
