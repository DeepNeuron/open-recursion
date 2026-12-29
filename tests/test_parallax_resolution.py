"""Conditional intervention search on a fixed six-chart atlas."""
from pathlib import Path
import shutil
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1] / "playground" / "parallax"
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(not NODE, reason="Requires Node")


def run(code):
    subprocess.run([NODE, "-e", """
        const assert=require('node:assert/strict');
        const C=require('./convergence.js'), R=require('./resolution.js');
        const c=C.defaultPair(), p=R.defaults(), plan=()=>R.plan(c,p);
    """ + code], cwd=ROOT, check=True)


def test_conditional_minimum_ties_and_outcomes():
    run("""
        const r=plan();
        assert.deepEqual(r.candidates.map(q=>q.cost),[1,3,6,8]);
        assert.deepEqual(r.optima[0].actions,[3]);
        assert.deepEqual(r.optima[0].predicted,[4,1,2]);
        assert.equal(R.replay(c,p,0,[4,1,2]).after.status,'glues');
        assert.equal(R.replay(c,p,0,c.bridges).after.status,'obstructed');
        assert.equal(R.replay(c,p,0,null).after,null);
        assert.throws(()=>R.replay(c,p,0,[4,1,1]));
        assert.throws(()=>R.replay(c,p,0,[5,1,2]));
        const alt=R.replay(c,p,2,[5,2,3]);
        assert.equal(alt.status,'prediction missed');
        assert.equal(alt.after.status,'glues');
        assert.deepEqual(c,C.defaultPair());
        p.costs[3]=3;
        assert.equal(plan().optima.length,2);
        p.budget=2;
        assert.equal(plan().status,'over budget');
        assert.throws(()=>R.replay(c,p,0,c.bridges));
        p.costs[4]=0;
        assert.deepEqual(plan().optima[0].actions,[4]);
    """)


def test_local_and_missing_data_abstention():
    run("""
        c.bridges[2]=2;
        assert.equal(plan().minimum,0);
        c.bridges[1]=null;
        assert.equal(plan().minimum,null);
        c.observers[0].edges[2]=0;
        for (const face of [true,false]) {
          c.observers[0].face=face;
          assert.equal(plan().status,'local failure');
        }
        for (const bad of [-1,1.1,NaN,Infinity,null]) {
          p.costs[0]=bad;
          assert.throws(plan);
        }
    """)


def test_cost_oracle_and_coordinate_relabeling():
    run("""
        for (let i=-2;i<=2;i++) for (let j=-2;j<=2;j++) for (let k=-2;k<=2;k++) {
          c.bridges=[i,j,k];
          p.costs=[2,1,4,1,5];
          const demands=[i,j+3,k+2];
          let best=p.costs[4];
          // Independent brute force over candidate integers and local audit choice.
          for (let d=-6;d<=6;d++) for (const audit of [0,1]) {
            if (!demands.includes(d) || (audit && k+2-1!==d)) continue;
            const prices=[2,1,audit?1:4];
            best=Math.min(best,demands.reduce((s,x,t)=>s+(x===d?0:prices[t]),0));
          }
          const r=plan();
          assert.equal(r.minimum,best);
          for (const q of r.candidates) assert.equal(q.witness.status,'glues');
          // Move A's W origin by +7 and transform all incident records.
          const other=C.defaultPair();
          other.observers[0].edges=[2,10,12];
          other.bridges=[i,j,k-7];
          assert.equal(R.plan(other,p).minimum,best);
        }
    """)
