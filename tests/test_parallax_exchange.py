"""Observer exchange controls, using prior reports only."""
from pathlib import Path
import shutil
import subprocess

import pytest


NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parents[1] / "playground" / "parallax"
pytestmark = pytest.mark.skipif(not NODE, reason="Requires Node")


def check(code):
    subprocess.run([NODE, "-e", """
      const assert = require('node:assert/strict');
      const E = require('./exchange.js');
      const near = (x,y)=>assert.ok(Math.abs(x-y)<1e-10);
      const a = {observer:'A',date:'2026-06-01',question:'Trial 60',domain:'Radio',evidence:'Record A',
        access:'raw',origin:'X',pattern:'timed',p:0.9,alternative:null,result:null};
      const b = {...a,observer:'B',access:'brief',origin:'Y',pattern:'pooled',p:0.45};
      const history = (observer,env,p,n=5)=>Array.from({length:n},(_,i)=>({...env,
        date:'2026-05-01',observer,origin:env.access+i,question:env.access+i,p}));
      const past = [...history('A',a,0.8),...history('A',b,0.4),...history('B',a,0.7),...history('B',b,0.3)];
      const run = (data=past,x=a,y=b)=>E.reconstruct([x,y,...data],0,1);
    """ + code], cwd=ROOT, check=True)


def test_four_cells_change_and_signed_decomposition():
    check("""
      const s=run();
      near(s.before,0.5); near(s.after,-0.3);
      near(s.changes[0],-0.4); near(s.changes[1],0.4);
      near(s.decomposition.environment,0.4);
      near(s.decomposition.observer,0.1);
      near(s.decomposition.interaction,0);
      near(s.replayErrors[0],-0.1);
      near(s.decomposition.observer+s.decomposition.environment,s.before);
      near(s.decomposition.observer-s.decomposition.environment,s.after);
      const reverse=run(past,b,a);
      near(reverse.after,-s.after);
      near(reverse.before,-s.before);
      near(reverse.changes[1],s.changes[0]);
    """)


def test_no_outcome_donor_or_future_leakage():
    check("""
      const s=run();
      const answer={date:'2026-07-01',y:1,source:'Future key',check:'independent'};
      const changed = past.map(r=>({...r,result:answer,alternative:{p:0.99,change:'Future'}}));
      const extra = ['2026-06-01','2026-08-01'].map(date=>({...past[0],date,question:date,p:0}));
      assert.deepEqual(run([...changed,...extra],{...a,result:answer},{...b,result:answer}),s);
      assert.deepEqual(run(past,{...a,p:0},{...b,p:1}).matrix,s.matrix);
      const donor = past.map(r=>r.observer==='B'?{...r,p:0}:r);
      assert.deepEqual(run(donor).matrix[0],s.matrix[0]);
    """)


def test_same_environment_identity_and_same_origin_warning():
    check("""
      const s=run(past,a,{...b,pattern:a.pattern,access:a.access,origin:'x'});
      assert.ok(s.linked);
      near(s.changes[0],0); near(s.changes[1],0);
      near(s.decomposition.environment,0);
      near(s.after,s.before);
    """)


def test_insufficient_support_abstains_without_borrowing():
    check("""
      const thin = run(past.slice(1));
      assert.equal(thin.matrix[0][0].n,4);
      assert.equal(thin.matrix[0][0].p,null);
      assert.equal(thin.changes[0],null);
      near(thin.after,-0.3);
      assert.equal(thin.decomposition,null);
      for(const patch of [{pattern:''},{pattern:undefined},{access:'unknown'},{access:'closed'},{origin:''}])
        assert.equal(run(past,a,{...b,...patch}).after,null);
      const mismatch=run(past.map(r=>({...r,domain:'IR'})));
      assert.equal(mismatch.before,null);
      assert.equal(mismatch.after,null);
    """)


def test_reused_acquisitions_and_one_record_sensitivity():
    check("""
      const extra=[{...past[0],origin:'y',question:'copy of target'},
        {...past[0],origin:'another',question:'another',p:0.2}];
      const cell=run([...past,...extra]).matrix[0][0];
      assert.equal(cell.excluded.target,1);
      near(cell.range[0],0.68); near(cell.range[1],0.8);
      const s=run([...past,{...past[0],question:'recycled'}]);
      assert.equal(s.matrix[0][0].excluded.repeated,2);
      assert.equal(s.matrix[0][0].p,null);
    """)


def test_matching_and_invalid_comparisons():
    check("""
      assert.deepEqual(E.groups([a,b,{...a,date:'2026-06-02'}]),[[0,1]]);
      for(const patch of [{date:'2026-06-02'},{domain:'IR'},{question:'Other'},
                          {observer:'A'},{pattern:123}])
        assert.throws(()=>run(past,a,{...b,...patch}));
      assert.throws(()=>E.reconstruct([a,b],0,0));
      assert.throws(()=>E.reconstruct([a,b],0,2));
    """)
