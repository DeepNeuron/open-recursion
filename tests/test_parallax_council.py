"""Finite model disagreement, revisions, allocation and timing."""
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
        const C=require('./council.js'), s=C.solve();
        const trial=(test,yes)=>({type:'trial',test,yes});
        const probe=role=>({type:'probe',role,pass:[false,false,true]});
        const close=(a,b)=>assert(Math.abs(a-b)<1e-9);
    """ + code], cwd=ROOT, check=True)


def test_shared_predictions_dissent_and_revisions():
    run("""
        assert.deepEqual(C.solve([trial(0,true)]).weights,s.weights);
        assert.deepEqual(s.dissent.map(x=>x.preferred),[0,1,2]);
        const events=[trial(1,false),probe(1)];
        const x=C.solve(events);
        close(x.weights[0],.02/.78);
        close(x.weights[2],.5/.78);
        assert.deepEqual(x.weights,C.solve(events.slice(0,1)).weights);
        events.push({type:'withdraw',at:0});
        const y=C.solve(events);
        assert.deepEqual(y.weights,s.weights);
        assert.deepEqual(y.skills,x.skills);
        assert.equal(events.length,3);
        const many=Array(160).fill(trial(1,false));
        assert(C.solve(many).weights.every(w=>w>0));
        assert.throws(()=>C.solve([...many,trial(1,true)]));
        assert(C.solve([...many,{type:'withdraw',at:10}]));
    """)


def test_deadline_and_model_protection():
    run("""
        assert.equal(s.choose.action,1);
        assert.equal(s.decision.test,1);
        assert.deepEqual([s.decision.yes,s.decision.no],[1,2]);
        close(s.decision.score,62.056);
        close(s.forecasts[0].gain,-1);
        assert.equal(C.solve([],{delay:2,protection:0}).decision.action,1);
        assert.equal(C.solve([],{delay:1,protection:1}).decision.action,1);
        assert.equal(C.solve(Array(9).fill(trial(1,true))).choose.action,0);
        assert.equal(C.solve(Array(3).fill(trial(1,false))).choose.action,2);
    """)


def test_matched_trials_can_reverse_assignments():
    run("""
        const x=C.solve([...Array(8).fill(probe(0)),
          ...Array(8).fill({type:'probe',role:2,pass:[true,false,false]})]);
        assert.deepEqual(x.weights,s.weights);
        assert.deepEqual(x.teams[1].team,[2,1,0]);
        assert.equal(x.nextProbe,1);
        for (const t of x.teams) {
          assert.equal(new Set(t.options.map(o=>o.team.join(''))).size,6);
          for (const o of t.options) {
            assert.equal(new Set(o.team).size,3);
            assert(o.quality<=t.quality+1e-10);
          }
        }
    """)


def test_no_lookahead_or_undervaluing_dissent():
    run("""
        for (const protection of [0,.4,1]) for (const delay of [0,1,10]) {
          const x=C.solve([trial(1,true)],{protection,delay});
          const score=u=>(1-protection)*u.reduce((a,v,m)=>a+v*x.weights[m],0)+protection*Math.min(...u);
          const all=x.teams.flatMap(t=>t.options.map(o=>o.utility));
          const scores=all.map(score);
          for (const row of C.likelihood) for (const y of all) for (const n of all)
            scores.push(score(row.map((p,m)=>p*y[m]+(1-p)*n[m]-delay)));
          close(x.decision.score,Math.max(...scores));
        }
    """)


def test_guardrails():
    run("""
        for (const e of [{type:'withdraw',at:0},probe(3),trial(2,true),trial(0,null),
                         {type:'probe',role:1,pass:[true]}]) assert.throws(()=>C.solve([e]));
        const seq=[probe(1),{type:'withdraw',at:0}];
        for (const at of [0,1]) assert.throws(()=>C.solve([...seq,{type:'withdraw',at}]));
        assert.throws(()=>C.solve([],{delay:NaN,protection:1}));
        assert.throws(()=>C.solve([],{delay:3,protection:1.1}));
    """)


def test_clock_handoff_preserves_the_dispute():
    run("""
        const R=require('./resolution.js'), c=require('./convergence.js').defaultPair();
        const snapshot={report:R.plan(c),outcome:R.replay(c,R.defaults(),0,c.bridges)};
        const x=C.solve([],C.defaults(),snapshot);
        assert.deepEqual(x.scenario.shifts,[4,5]);
        assert.deepEqual(x.scenario.ideal[1],[0,.5,1]);
        assert.equal(x.scenario.tests[1],'Shift equals 5 ms');
        assert.equal(snapshot.report.before.status,'obstructed');
        snapshot.outcome=R.replay(c,R.defaults(),0,[4,1,2]);
        assert.throws(()=>C.solve([],C.defaults(),snapshot));
    """)
