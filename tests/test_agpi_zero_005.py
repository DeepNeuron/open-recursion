import json
from pathlib import Path
import subprocess
import sys

import pytest

from research.agpi_zero_005 import memory as m

ROOT = Path(__file__).resolve().parents[1] / "research/agpi_zero_005"


def test_results_and_brute_force():
    assert subprocess.check_output([sys.executable, str(ROOT / "experiment.py")]) == (
        ROOT / "report.json").read_bytes()
    subprocess.run([sys.executable, str(ROOT / "independent.py")], check=True)


def test_different_processes_and_conflicting_references(tmp_path):
    path = tmp_path / "case.jsonl"

    def run(action, *args):
        return subprocess.check_output(
            [sys.executable, str(ROOT / "memory.py"), action, str(path), *args],
            text=True).strip()

    r1 = run("record", "observed", "0000", "111010")
    old = path.read_bytes()
    first, = json.loads(run("recall", r1))
    assert first["active_prefix"] == "00" and first["possible_words"] == 4
    assert first["false_reply_ids_forced"] == []
    assert first["refuted_without_budget"] == ["all replies true"]
    r2 = run("review", r1, "mistaken reference", "0001")
    r3 = run("review", r2, "simulator", "0000")
    a, b, c = json.loads(run("recall", r3))
    assert path.read_bytes().startswith(old) and a == first
    assert [e["step"] for e in b["false_if_reference_correct"]] == [6]
    assert [e["step"] for e in c["false_if_reference_correct"]] == [4, 5]
    assert b["draft_bits_refuted"] == [] and c["draft_bits_refuted"] == [4]
    assert a["steps"][3]["rule"] == "flip"
    assert c["false_if_reference_correct"][0]["expected"] == 1
    assert not c["budget_exceeded"]
    with pytest.raises(ValueError):
        m.append(path, r2, "stale", "0000")
    assert len(m.recall(path, r3)) == 3


def test_same_active_state_different_history():
    a, b = [m.capture("probe", "0000", r) for r in ("111010", "111001")]
    assert a["active_prefix"] == b["active_prefix"] == "00"
    assert a["draft"] == b["draft"]
    assert m.diagnose(a["draft"], a["replies"], "0000") == [4, 5]
    assert m.diagnose(b["draft"], b["replies"], "0000") == [4, 6]


def test_empty_prefix_retains_counterevidence(tmp_path):
    p = tmp_path / "empty.jsonl"
    obs = m.capture("teacher", "0000", "000000")
    assert obs["active_prefix"] == "" and obs["possible_words"] == 16
    head = m.save(p, obs)
    new = m.append(p, head, "witness", "0000")
    before, after = m.recall(p, new)
    assert before["denying_checks"] == [5, 6]
    assert after["draft_bits_refuted"] == [1, 2, 3, 4]
    assert [e["step"] for e in after["false_if_reference_correct"]] == [1]


def test_receipt_and_replay(tmp_path):
    p = tmp_path / "history"
    a = m.capture("teacher", "00", "0110")
    r1 = m.save(p, a)
    with pytest.raises(FileExistsError):
        m.save(p, a)
    before = p.read_bytes()
    r2 = m.append(p, r1, "reference", "00")
    p.write_bytes(before)
    with pytest.raises(ValueError, match="receipt"):
        m.recall(p, r2)
    a["reason"] = "edited"
    p.write_bytes(m.encode(a))
    with pytest.raises(ValueError, match="receipt"):
        m.recall(p, r1)
    with pytest.raises(ValueError, match="replay"):
        m.recall(p, m.receipt(p.read_bytes()))


def test_outside_assumption():
    t = json.loads((ROOT / "report.json").read_text())["triple"]
    a = m.capture("control", t["guesses"], t["replies"])
    b = m.review(a, "known target", t["reference"])
    assert a["withheld"] == 0
    assert b["budget_exceeded"] and not b["prior_prefix_valid"]
    assert b["draft_bits_refuted"] == [32]


@pytest.mark.parametrize("g,r", [("", "00"), ("0", "01"), ("1", "11?")])
def test_malformed(g, r):
    with pytest.raises(ValueError):
        m.capture("test", g, r)


def test_status_quarantines_challenged_prefix(tmp_path):
    p = tmp_path / "history"
    a = m.capture("teacher", "0000", "111010")
    r1 = m.save(p, a)
    assert m.status(p, r1)["available_prefix"] == "00"
    r2 = m.append(p, r1, "source A", "0000")
    assert m.status(p, r2)["available_prefix"] == "00"
    r3 = m.append(p, r2, "source B", "0001")
    assert m.status(p, r3)["conflicting_references"]
    assert not m.status(p, r3)["available_prefix"]
    r4 = m.append(p, r3, "source C", "1111")
    assert m.status(p, r4)["budget_challenged"]
    assert m.recall(p, r4)[0] == a
