"""Check graph prediction annotations and the two illustrative models."""
import json
from pathlib import Path
import shutil
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[1] / "playground" / "parallax"
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(not NODE, reason="Node needed for browser calculation checks")


def evaluate(expr):
    js = "const {rounds,score,clock,posterior,apparent}=require('./prediction.js');"
    return json.loads(subprocess.check_output(
        [NODE, "-e", js + "console.log(JSON.stringify(" + expr + "))"], cwd=ROOT, text=True))


def test_targets_and_sources_exist():
    data = json.loads((ROOT / "records.js").read_text(encoding="utf-8")
                      .split("const PARALLAX = ")[1].strip().removesuffix(";"))
    cases = {c["id"]: c for c in data["cases"]}
    rounds = evaluate("rounds")
    assert [r["id"] for r in rounds] == list(cases)
    for r in rounds:
        assert r["target"] in {n["id"] for n in cases[r["id"]]["nodes"]}
        assert r["source"] in data["sources"] and r["locator"] and r["future"]
        assert len(r["candidates"]) == 3
        assert all(o in (0, 1, None) and reason for _, _, o, reason in r["candidates"])


def test_score_ignores_unresolved_and_abstains_if_empty():
    assert evaluate("score(rounds[0],[100,0,100])") == {"count": 2, "brier": 0}
    assert evaluate("score(rounds[0],[0,100,0])") == {"count": 2, "brier": 1}
    assert evaluate("score({candidates:[[0,0,null]]},[100])") == {"count": 0, "brier": None}
    assert evaluate("rounds.map(r=>score(r,[50,50,50]).brier)") == [0.25] * 4
    assert evaluate("""[[10],[100,0,101],[0,25.5,0],[0,null,0]].every(p=>{
      try {score(rounds[0],p);return false;} catch {return true;}
    })""")


def test_assumed_dependence_and_clock_units():
    assert evaluate("[posterior(0),posterior(1)]") == pytest.approx([0.45, 1/12])
    assert evaluate("posterior(.5)") == pytest.approx(.00855 / (.00855 + .05445))
    assert evaluate("[apparent(0),apparent(90)]") == pytest.approx([0, 0.99])
    assert evaluate("apparent(10)") > 6
    assert evaluate("clock(1)*86400*1e12") == pytest.approx(9.431, abs=0.002)
    assert evaluate("clock(0.001)") == pytest.approx(1.0915e-19, abs=1e-23)


def test_rank_holds_out_current_edges_and_ignores_gaps():
    code = """
    const {rounds, rank} = require('./prediction.js');
    const json = require('fs').readFileSync('records.js','utf8').split('const PARALLAX = ')[1];
    const {cases} = JSON.parse(json.trim().slice(0,-1));
    for (const {id,target} of rounds) {
      const held = cases.find(c => c.id === id);
      const before = rank(cases,id,target);
      const noLinks = cases.map(c => c === held ? {...c,edges:[]} : c);
      const assert = require('node:assert/strict');
      assert.deepEqual(rank(noLinks,id,target),before);
      assert.ok(before.length > 1);
      for (const [i,row] of before.entries()) {
        assert.notEqual(row.id,target);
        assert.notEqual(held.nodes.find(n => n.id === row.id).kind,'gap');
        assert.ok(!i || row.weight <= before[i-1].weight);
      }
    }
    """
    subprocess.run([NODE, "-e", code], cwd=ROOT, check=True)
