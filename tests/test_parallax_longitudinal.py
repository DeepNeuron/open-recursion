"""Time separation, access composition and out-of-domain controls."""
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
      const L = require('./longitudinal.js');
      const config = {observer:'A',domain:'Radio',target:'IR',from:'2026-01-01',
        split:'2026-04-01',end:'2026-06-30'};
      const sample = (name,date,n,k,access='raw',domain='Radio') =>
        Array.from({length:n},(_,i)=>({question:name+i,observer:'A',domain,date,p:0.85,
          access,origin:name+i,evidence:'source',alternative:null,
          result:{y:Number(i<k),date,source:'key',check:'independent'}}));
      const early = sample('a',config.from,10,5);
      const late = sample('b',config.split,10,5);
      const away = sample('c',config.end,10,10,'raw','IR');
      const run = (...sets)=>L.evaluate(sets.flat(),config);
    """ + code], cwd=ROOT, check=True)


def test_held_out_transfer_and_reference_control():
    check("""
      const s = run(early,late,away);
      assert.equal(s.cells[0].frozen,0.5);
      assert.ok(Math.abs(s.drift.change)<1e-12);
      assert.equal(s.label,'worse');
      assert.ok(s.control.penalty<0 && s.transfer.penalty>0);
      assert.equal(s.transfer.adjusted,0.25);
      assert.equal(s.transfer.n,10);
      assert.equal(run(early,late,away.slice(1)).label,'insufficient');
      assert.equal(run(early,late,away.map((r,i)=>({...r,result:{...r.result,y:i%2}}))).label,'better');
    """)


def test_access_shift_and_within_cell_deterioration():
    check("""
      const s = run(early,late,sample('z',config.from,10,1,'brief'),
        sample('d',config.split,30,3,'brief'));
      assert.ok(s.recent.gap>s.base.gap);
      assert.ok(Math.abs(s.drift.change)<1e-12);
      assert.equal(s.months[1].access.brief,30);
      const drift = run(early,sample('x',config.end,10,1));
      assert.ok(drift.drift.change>0.39);
      const unmatched = run(early,sample('x',config.end,10,1,'brief'));
      assert.equal(unmatched.drift.change,null);
      assert.equal(unmatched.control.unmatched,10);
      assert.equal(unmatched.control.penalty,null);
    """)


def test_excludes_late_labels_and_keeps_pending_access_without_leakage():
    check("""
      const pending = {...early[0],result:{...early[0].result,date:config.split}};
      const future = {...late[0],result:{...late[0].result,date:'2026-07-01'}};
      const s = run(pending,future);
      assert.equal(s.base.n+s.recent.n,0);
      assert.equal(s.base.excluded.pending,1);
      assert.equal(s.months.length,2);
      assert.deepEqual(s,run({...pending,result:null},{...future,result:null}));
      assert.deepEqual(run(early).base,run(early,late,away).base);
      assert.equal(run(early,sample('q','2026-07-01',5,4)).months.length,1);
    """)


def test_shared_origins_and_unverified_rows_do_not_transfer():
    check("""
      const s = run(early,late,{...away[0],origin:'a0'},{...away[1],origin:'B0'},
        {...away[2],access:undefined},{...away[3],origin:''},
        {...away[4],result:{...away[4].result,check:'self'}});
      assert.equal(s.base.n,10);
      assert.equal(s.recent.n,9);
      assert.equal(s.other.n,0);
      assert.equal(s.other.excluded.reused,2);
      assert.equal(s.other.excluded.verification,1);
      assert.equal(s.other.excluded.missing,1);
      assert.equal(s.other.excluded.access,1);
      assert.equal(s.other.access.unknown,1);
    """)


def test_missing_support_observer_separation_and_dates():
    check("""
      const s = run(early.slice(0,4),late,away);
      assert.equal(s.drift.change,null);
      assert.equal(s.transfer.n,0);
      assert.equal(s.label,'insufficient');
      assert.equal(run(early.map(r=>({...r,observer:'Z'}))).base.n,0);
      for (const patch of [{target:'Radio'},{from:config.split},{split:'2026-02-30'},{end:config.from}])
        assert.throws(()=>L.evaluate(early,{...config,...patch}));
    """)


def test_month_is_split_at_cutoff_and_unknown_access_is_visible():
    check("""
      const settings = {...config, split:'2026-01-15'};
      const mixed = [...early, ...sample('x','2026-01-15',10,0),
        {...late[0],date:'2026-01-16',access:'unknown',result:null}];
      const s = L.evaluate(mixed,settings);
      assert.deepEqual(s.months.map(m=>m.month),['2026-01','2026-01']);
      assert.deepEqual(s.months.map(m=>m.period),['Earlier','Test']);
      assert.equal(s.months[1].access.unknown,1);
      assert.equal(s.months[1].n,10);
      assert.equal(s.months[1].total,11);
      assert.ok(Math.abs(s.months[1].gap-0.85)<1e-12);
      assert.equal(s.months[0].yes,5);
    """)
