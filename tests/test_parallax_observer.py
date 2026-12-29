"""Offline observer projections and dated scoring controls."""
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
      const O = require('./observer.js');
      const F = require('./field.js');
      const c = {...F.start,sourceLog:'trusted'};
      const count = (s,k) => O.stages.map((_,i)=>s.pairs.filter(p=>p[k][i]).length);
      const r = {observer:'A',domain:'radio',date:'2026-01-01',p:0.75,question:'Q1',evidence:'log',
        alternative:{p:0.5,change:'summary only'},result:null};
      const yes = {date:'2026-01-02',y:1,source:'instrument'};
      const rows = O.resolve([r],0,yes);
      const score = (data,date='2026-01-03') => O.stats(data,'A','radio',date);
    """ + code], cwd=ROOT, check=True)


def test_observer_and_stage_dependence_without_post_selection():
    check("""
      const s = O.compare(c,'B','b','direct');
      assert.equal(s.pairs.length,15);
      assert.deepEqual(count(s,'before'),[6,0,0]);
      assert.deepEqual(count(s,'after'),[6,11,6]);
      assert.deepEqual(O.compare({...c,reportA:'hit',reportB:'gap'},'B','b','direct'),s);
      const a = O.compare(c,'A','b','direct');
      assert.deepEqual(count(a,'before'),[9,9,9]);
      assert.deepEqual(a.before,a.after);
      assert.equal(c.b,'brief');
    """)


def test_opacity_removes_separation_and_unknowns_overlap():
    check("""
      const s = O.compare({...c,b:'direct'},'B','sourceLog','opaque');
      const pair = s.pairs.find(p=>p.i===4 && p.j===5);
      assert.deepEqual(pair.before,[false,true,false]);
      assert.deepEqual(pair.after,[false,false,false]);
      const mixed = O.compare({...c,b:'direct'},'B','sourceLog','any');
      assert.deepEqual(mixed.pairs.find(p=>p.i===4 && p.j===5).after,pair.after);
      for (const side of ['A','B']) for (const key of Object.keys(O.axes)) {
        const same = O.compare(c,side,key,c[key]);
        assert.deepEqual(same.before,same.after);
      }
    """)


def test_cutoff_hides_future_outcomes_and_separates_domains():
    check("""
      const data = [...rows,{...r,domain:'optics'},{...r,observer:'B'},
        {...r,date:'2026-01-04',question:'future'}];
      const early = score(data,'2026-01-01');
      assert.deepEqual(early.history,[r]);
      assert.equal(early.brier,null);
      assert.equal(early.gain,null);
      assert.equal(score(data).history.length,1);
      assert.equal(score(data).brier,0.0625);
      assert.equal(score(data).bias,-0.25);
      assert.equal(score(data).gain,-0.1875);
      assert.equal(score(data).losses,1);
      assert.equal(r.result,null);
    """)


def test_ties_missing_pairs_and_simultaneous_resolutions():
    check("""
      const tie = {...r,p:0.5,question:'Q2',result:yes,alternative:null};
      const miss = {...r,question:'Q3',result:{...yes,y:0,date:'2026-01-03'}};
      const s = score([miss,tie,...rows]);
      assert.equal(s.n,3);
      assert.equal(s.accuracy,0.5);
      assert.equal(s.calls,2);
      assert.equal(s.paired,2);
      assert.equal(s.wins,1);
      assert.equal(s.gain,0.0625);
      assert.deepEqual(s.series.map(p=>p.n),[2,3]);
      assert.equal(s.series[0].brier,0.15625);
      assert.equal(score([tie]).accuracy,null);
      assert.equal(score([tie]).brier,0.25);
    """)


def test_reject_invalid_imports_duplicates_and_revisions():
    check("""
      for (const patch of [{p:1.1},{p:'0.1'},{date:'2026-02-30'},{observer:''},
         {alternative:{p:0.5}},{result:{...yes,date:'2025-01-01'}},
         {result:{...yes,source:''}},{result:{...yes,y:true}}])
        assert.throws(()=>O.validate([{...r,...patch}]));
      assert.throws(()=>O.validate([...rows,r]));
      assert.throws(()=>O.resolve(rows,0,{...yes,y:0}));
      assert.deepEqual(O.validate(JSON.parse(JSON.stringify(rows))),rows);
    """)
