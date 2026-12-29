"""Paired answer-key controls, adapted from XinchenHuang's example in Agent Skills #740."""

import itertools
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "skills/independent-review/examples/shared_answer_key.py"


def run(*args, code=0):
    proc = subprocess.run([sys.executable, "-I", str(EXAMPLE), *args],
                          text=True, capture_output=True)
    assert proc.returncode == code, proc.stderr
    return json.loads(proc.stdout)


def test_prompt_withholds_labels_implementations_and_scores():
    assert run("prompt") == {
        "requirement": "Accept a box with at most 10 items.",
        "cases": {"A": 9, "B": 10, "C": 11},
    }


def test_only_the_boundary_label_changes_and_reverses_the_winner():
    report = run("check", "accept", "accept", "reject")
    bad, good = (report["controls"][key] for key in ("supplied", "corrected"))
    assert bad["key"] == {"A": "accept", "B": "reject", "C": "reject"}
    assert good["key"] == {"A": "accept", "B": "accept", "C": "reject"}
    assert bad["disagreements"] == ["B"]
    assert good["disagreements"] == []
    assert bad["scores"] == dict(baseline=2, candidate=3, total=3, winner="candidate")
    assert good["scores"] == dict(baseline=3, candidate=2, total=3, winner="baseline")
    assert report["reviewer_scores"] == good["scores"]


def test_only_one_of_eight_label_vectors_passes_both_controls():
    for labels in itertools.product(("accept", "reject"), repeat=3):
        correct = labels == ("accept", "accept", "reject")
        report = run("check", *labels, code=0 if correct else 1)
        assert report["passes_pair"] is correct


@pytest.mark.parametrize("answers", [("accept", "reject"), ("accept", "unknown", "reject")])
def test_incomplete_or_invalid_predictions_are_not_scored(answers):
    proc = subprocess.run([sys.executable, "-I", str(EXAMPLE), "check", *answers],
                          text=True, capture_output=True)
    assert proc.returncode == 2 and not proc.stdout


@pytest.mark.skipif(not shutil.which("node"), reason="optional second scoring implementation")
def test_node_replays_the_same_keys():
    controls = run("check", "accept", "accept", "reject")["controls"]
    # This is a second scoring implementation, still dependent on the same labels.
    js = """
    const keys = JSON.parse(process.argv[1]);
    const scores = keys.map(key => [n => n <= 10, n => n < 10].map(rule =>
      ['A', 'B', 'C'].filter((id, i) => (rule(i + 9) ? 'accept' : 'reject') === key[id]).length));
    console.log(JSON.stringify(scores));
    """
    keys = [controls[name]["key"] for name in ("supplied", "corrected")]
    assert json.loads(subprocess.check_output(["node", "-e", js, json.dumps(keys)])) == [
        [2, 3], [3, 2],
    ]
