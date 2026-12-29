"""PARALLAX-005 controls for conditional claim updates."""
import shutil
import subprocess
from pathlib import Path

import pytest


NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parents[1] / "playground" / "parallax"
pytestmark = pytest.mark.skipif(not NODE, reason="Node needed for the offline model")


def check(code):
    subprocess.run([NODE, "-e", """
      const assert = require('node:assert/strict');
      const S = require('./standing.js');
      const target = {observer:'A',domain:'Radio',question:'Target',date:'2026-03-01',
        evidence:'Sensor',p:0.8,access:'raw',origin:'NEW',alternative:null,result:null};
      const rows = Array.from({length:20},(_,i)=>({...target,question:'Trial '+i,origin:'ID'+i,
        date:'2026-01-01',p:i<8 || i===10 || i===11 ? 0.8 : 0.2,
        result:{date:'2026-02-01',source:'Independent key',check:'independent',y:Number(i<10)}}));
      const run = (data=rows,t=target,link='independent',ids=[]) =>
        S.assess([t,...data],0,0.2,link,ids);
    """ + code], cwd=ROOT, check=True)


def test_calibration_counts_smoothing_and_downward_updates():
    check("""
      const s = run();
      assert.ok(Math.abs(s.ratio-3)<1e-12);
      assert.ok(Math.abs(s.updated-3/7)<1e-12);
      assert.equal(s.calibration[4].observed,0.8);
      assert.equal(s.calibration[0].interval,null);
      const [lo,hi] = s.calibration[4].interval;
      assert.ok(lo<0.5 && hi>0.9 && hi<1);
      assert.ok(run(rows,{...target,p:0.2}).updated<0.2);
      assert.equal(run(rows,{...target,p:1}).selected,4);
      assert.equal(run(rows,{...target,p:0.7999}).updated,null);
    """)


def test_access_is_matched_and_domain_history_cannot_transfer():
    check("""
      for (const patch of [{domain:'IR'},{observer:'B'},{access:'brief'},{access:'closed'},
                            {access:undefined}]) {
        const s = run(rows,{...target,...patch});
        assert.equal(s.n,0);
        assert.equal(s.brier,null);
        assert.equal(s.updated,null);
      }
      const overconfident = rows.map(r=>({...r,question:'Brief '+r.question,access:'brief',result:{...r.result,y:1-r.result.y}}));
      assert.ok(run([...rows,...overconfident],{...target,access:'brief'}).updated<0.2);
    """)


def test_prior_overlap_vetoes_declaration_and_duplicates_do_not_count():
    check("""
      for (const link of ['copy','separate','unknown'])
        assert.equal(run(rows,target,link).updated,null);
      const s = run(rows,target,'independent',[' new ']);
      assert.deepEqual(s.blocked,['copy']);
      assert.equal(s.ratio,null);
      assert.equal(run(rows,{...target,origin:''}).updated,null);
      const duplicate = {...rows[0],question:'Another report',origin:'id0'};
      const d = run([...rows,duplicate]);
      assert.equal(d.n,19);
      assert.equal(d.excluded.ambiguous,2);
      assert.equal(d.updated,null);
      assert.equal(run(rows,{...target,origin:'ID0'}).excluded.reused,1);
      assert.equal(run(rows,target,'independent',['ID0']).n,19);
    """)


def test_no_future_or_same_day_leakage_and_legacy_abstention():
    check("""
      const r = rows[0];
      const extras = [null,{...r.result,date:target.date},{...r.result,date:'2026-04-01'}]
        .map((result,i)=>({...r,question:'pending'+i,result}));
      const s = run([...rows,...extras]);
      assert.equal(s.excluded.unresolved,3);
      assert.deepEqual(s.support,run().support);
      assert.deepEqual(run(rows,{...target,result:{...r.result,date:target.date}}),run());
      for (const check of ['unknown','self','shared',undefined]) {
        const data = rows.map(t=>({...t,result:{...t.result,check}}));
        assert.equal(run(data).excluded.verification,20);
        assert.equal(run(data).updated,null);
      }
      const legacy = rows.map(({origin,access,...r})=>r);
      assert.equal(run(legacy).updated,null);
    """)


def test_fail_closed_on_invalid_inputs_and_absent_classes():
    check("""
      for (const p of [NaN,0,1,-1,Infinity])
        assert.throws(()=>S.assess([target],0,p,'independent'));
      assert.throws(()=>run(rows,target,'typo'));
      assert.throws(()=>run(rows,{...target,origin:3}));
      assert.throws(()=>run(rows,{...target,access:'unlimited'}));
      assert.throws(()=>run([{...rows[0],result:{...rows[0].result,check:'good'}}]));
      assert.equal(run(rows.slice(0,10)).ratio,null);
      assert.equal(run([]).updated,null);
    """)
