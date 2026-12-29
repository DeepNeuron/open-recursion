"""Finite observer atlas controls, checked against the repository's exact instrument."""
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess

import pytest

from calibration.representation_gluing.gluing import analyze_gluing


NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parents[1] / "playground" / "parallax"
pytestmark = pytest.mark.skipif(not NODE, reason="Requires Node")


def run(code, data=None):
    script = """
        const assert=require('node:assert/strict');
        const C=require('./convergence.js'), c=C.defaultPair();
        const s=C.reconstruct(c);
    """ + code
    return subprocess.run([NODE, "-e", script], input=json.dumps(data), text=True,
                          cwd=ROOT, check=True, capture_output=True).stdout


def test_local_classes_global_obstruction_and_repair():
    run("""
        const [zero,one,two,three]=s.stages.map(t=>t.atlas);
        assert.equal(zero.status,'disconnected');
        assert.equal(zero.components,2);
        assert.equal(one.cycles.length,0);
        assert.equal(one.minBridgeEdit,null);
        assert.equal(two.status,'glues');
        assert.equal(two.rank,1);
        assert.deepEqual(three.charts.map(t=>t.status),['glues','glues']);
        assert.equal(three.status,'obstructed');
        assert.equal(three.rank,2);
        assert.deepEqual(three.cycles.map(t=>t.residual),[0,1]);
        assert.equal(three.minBridgeEdit,1);
        c.bridges[2]=2;
        const repaired=C.reconstruct(c);
        assert.deepEqual(repaired.stages[3].atlas.origins,[[0,2,5],[4,3,7]]);
        assert.equal(repaired.evidenceResidual,s.evidenceResidual);
        assert.equal(s.modelResidual,0);
        assert.equal(s.stages[6].atlas.status,'obstructed');
    """)


def test_gauge_invariance_and_face_declaration():
    run("""
        // New origins g_A=(2,0,5), g_B=(0,1,-2).
        c.observers[0].edges=[0,8,8];
        c.observers[1].edges=[0,1,1];
        c.bridges=[2,2,-4];
        const a=C.reconstruct(c).stages[3].atlas;
        assert.deepEqual(a.cycles,s.stages[3].atlas.cycles);
        assert.equal(a.minBridgeEdit,1);
        c.observers[0].edges[2]++;
        assert.equal(C.reconstruct(c).stages[3].atlas.status,'not-a-cocycle');
        c.observers[0].face=false;
        const b=C.reconstruct(c).stages[3].atlas;
        assert.equal(b.status,'obstructed');
        assert.equal(b.charts[0].rank,1);
        assert.equal(b.minBridgeEdit,null);
    """)


def test_equalization_all_orders_nonmonotonicity_and_bounded_floor():
    run("""
        assert.equal(s.controls.length,4);
        assert.equal(s.floor,Math.min(...s.controls.map(t=>t.gap)));
        assert.ok(s.floor>0);
        assert.equal(s.paths.length,6);
        for (const order of C.permutations) {
          const t=C.reconstruct({...c,order});
          assert.equal(s.evidenceResidual,t.evidenceResidual);
          assert.deepEqual(t.stages[3].visible,[[0,1,2],[0,1,2]]);
          assert.equal(t.stages[3].atlas.minBridgeEdit,1);
          assert.equal(t.modelResidual,0);
        }
        c.observers[1].interpret=[-3,0,0];
        const t=C.reconstruct(c);
        assert.ok(t.stages[1].gap>t.stages[0].gap);
        assert.equal(t.stages[3].atlas.status,'obstructed');
        c.observers[1].interpret=[...c.observers[0].interpret];
        assert.equal(C.reconstruct(c).floor,0);
    """)


def test_missing_values_never_become_agreement():
    run("""
        const pairs=Array.from({length:7},()=>[null,null]);
        pairs[0]=[0,1]; pairs[1]=[0,null]; pairs[2]=[0,0];
        assert.deepEqual(C.measured(pairs).slice(0,3).map(t=>t.gap),[1,null,0]);
        assert.throws(()=>C.measured([[1,0]]));
        assert.throws(()=>C.reconstruct({...c,order:'000'}));
        assert.throws(()=>C.reconstruct({...c,bridges:[1,2,0.5]}));
        assert.throws(()=>C.reconstruct({...c,bridges:[null,0,0]}));
        c.observers[0].prior=1;
        assert.throws(()=>C.reconstruct(c));
    """)


def test_browser_atlas_matches_python_reference():
    cases, expected = [], []
    for da, db, fa, fb, mask, dw in product([0, 1], [0, -1], [True, False],
                                             [True, False], range(8), [-1, 0, 1]):
        observers = [{"edges": [2, 3, 5+da], "face": fa}, {"edges": [-1, 4, 3+db], "face": fb}]
        bridges = [v if mask & (1 << i) else None for i, v in enumerate([4, 1, 2+dw])]
        cases.append([observers, bridges])
        edges, faces = {}, []
        for prefix, obs in zip("AB", observers):
            for pair, value in zip(("uv", "vw", "uw"), obs["edges"]):
                edges[tuple(prefix+i for i in pair)] = value
            if obs["face"]:
                faces.append(tuple(prefix+i for i in "uvw"))
        for i, t in zip("uvw", bridges):
            if t is not None:
                edges["A"+i, "B"+i] = t
        report = analyze_gluing([p+i for p in "AB" for i in "uvw"], edges, faces)
        status = "disconnected" if not mask and report.status == "glues" else report.status
        expected.append([status, report.components, len(report.cycles)-len(faces)])
    out = run("""
        const cases=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
        console.log(JSON.stringify(cases.map(([obs,edges])=>{
          const r=C.glue(obs,edges);
          return [r.status,r.components,r.rank];
        })));
    """, cases)
    assert json.loads(out) == expected
