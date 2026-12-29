"""Compare the browser arithmetic with claim-audit on the same synthetic counts."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from fractions import Fraction

import pytest

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(not NODE, reason="Node is needed for the browser scorer")


def node(code):
    return json.loads(subprocess.check_output(
        [NODE, "-e", "const {presets,score}=require('./playground/score.js');" + code],
        cwd=ROOT, text=True))


def test_presets_and_scoring_switch():
    cases = node("""
      const run = (i, changes={}) => score({...presets[i],...changes});
      console.log(JSON.stringify([run(0),run(1),run(2),run(3),
        run(0,{policy:'exclude'}),run(0,{policy:'unknown'}),run(2,{unit:'relative'})]));
    """)
    assert [v["verdict"] for v in cases] == [
        "mismatch", "unresolved", "mismatch", "match", "match", "unresolved", "match"]
    assert cases[0]["relative"] == [12, 12]
    assert cases[1]["required"] == 18
    assert cases[2]["points"] == [20, 20]
    assert cases[4]["n"] == 80
    assert cases[5]["relative"] == [12, 52]


def test_scoring_parity():
    pairs = node("""
      let pairs = [];
      for (const policy of ['exclude','fail','unknown'])
        for (const unit of ['relative','points'])
          for (const base of [0,1,3,6])
            for (const claim of [-50,0,25,50,100]) {
              const c = {total:6, base, wins:1, flagged:3, policy, unit, claim};
              pairs.push([c,score(c)]);
            }
      console.log(JSON.stringify(pairs));
    """)
    rows = []
    for i, (c, _) in enumerate(pairs):
        rows.append(dict(
            id=str(i), source="synthetic", claim="exact change", change=c["claim"],
            unit="relative_percent" if c["unit"] == "relative" else "percentage_points",
            baseline=dict(successes=c["base"], trials=6, unknown=0),
            candidate=dict(successes=1, trials=3 if c["policy"] == "exclude" else 6,
                           unknown=3 if c["policy"] == "unknown" else 0)))
    checker = ROOT / "skills/claim-audit/scripts/check_rates.py"
    answers = json.loads(subprocess.check_output(
        [sys.executable, "-I", str(checker)], input=json.dumps(rows), text=True))
    assert len(answers) == len(pairs) == 120
    for (c, actual), expected in zip(pairs, answers):
        if actual["verdict"] == "undefined":
            assert "baseline" in expected["reason"]
            assert actual["relative"] == [None, None]
            continue
        assert actual["verdict"] == expected["arithmetic"]
        assert actual["required"] == expected.get("required_unknown_successes")
        assert actual[c["unit"]] == pytest.approx([float(Fraction(x)) for x in expected["bounds"]])


def test_invalid_counts_and_fractional_target():
    assert node("""
      const assert = require('node:assert/strict');
      for (const patch of [{total:0},{total:201},{wins:81},{base:-1},{claim:0.5},
          {flagged:-1},{wins:0,flagged:100,policy:'exclude'},{policy:'invented'}])
        assert.throws(()=>score({...presets[0],...patch}));
      console.log(JSON.stringify(score({...presets[0], total:4,base:2,wins:2,
        flagged:2,policy:'unknown',claim:25}).fractional));
    """)


def test_evidence_rounds_match_claim_audit():
    data = node("""
      const {rounds, measure} = require('./playground/evidence.js');
      console.log(JSON.stringify(rounds.map(r => r.runs.map(run => [
        run, measure(run, 'exclude'), measure(run, 'fail')
      ]))));
    """)
    first, second = data
    assert first == second[:1]
    assert [run["id"] for run, *_ in second] == [17, 18]
    trail = json.loads((ROOT / "skills/independent-review/examples/shared-run.json").read_text())
    reviews = [v for v in trail["verifications"] if v["method"] == "review"]
    assert [r["evidence"]["ci_run"] for r in reviews] == ["suite-b/run-17"] * 2

    cases = []
    for (run, dashboard, plan), gain in zip(second, [12, 26], strict=True):
        assert run["claim"] == dashboard["gain"] == 40
        assert dashboard["n"] == run["total"] - run["flagged"]
        assert plan["n"] == run["total"] == 100
        assert plan["gain"] == gain
        for view in (dashboard, plan):
            cases.append(dict(
                id=str(len(cases)), source="synthetic", claim="relative gain",
                change=view["gain"], unit="relative_percent",
                baseline=dict(successes=run["base"], trials=run["total"], unknown=0),
                candidate=dict(successes=run["wins"], trials=view["n"], unknown=0)))
    checker = ROOT / "skills/claim-audit/scripts/check_rates.py"
    answers = json.loads(subprocess.check_output(
        [sys.executable, "-I", str(checker)], input=json.dumps(cases), text=True))
    assert [a["arithmetic"] for a in answers] == ["match"] * 4
