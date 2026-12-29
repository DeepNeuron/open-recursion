"""Finite-world invariants for the synthetic PARALLAX-003 view."""
from pathlib import Path
import shutil
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[1] / "playground" / "parallax"
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(not NODE, reason="Node needed for the offline model")


def check(code):
    subprocess.run([NODE, "-e", """
      const assert = require('node:assert/strict');
      const F = require('./field.js');
      const config = {a:'any',b:'any',lineage:'any',reportA:'any',reportB:'any'};
      const rows = F.analyze(config);
    """ + code], cwd=ROOT, check=True)


def test_channel_separation_and_same_input_controls():
    check("""
      assert.equal(rows.length, 6*4*4*2);
      for (const r of rows) {
        assert.equal(r.lineage==='copy' ? r.rawA : r.emission, r.rawB);
        assert.equal(r.auditA==='unavailable', r.a!=='direct');
        assert.equal(r.reportB==='withheld', r.b==='closed');
        if (r.a===r.b && r.rawA===r.rawB) assert.equal(r.reportA,r.reportB);
      }
      assert.equal(F.transport('10','raw','none').report,'clear');
      assert.equal(F.transport('10','brief','none').report,'ambiguous');
      assert.equal(F.transport('00','brief','none').report,'clear');
      assert.equal(F.transport('1?','raw','none').report,'gap');
      assert.equal(F.transport('11','closed','none').report,'withheld');
    """)


def test_equivalence_and_access_intervention():
    check("""
      const active = rows.filter(r=>r.id==='active');
      const pause = rows.filter(r=>r.id==='pause');
      const publicView = ({id,auditA,auditB,...other}) => other;
      assert.deepEqual(active.map(publicView),pause.map(publicView));
      const lateOnly = F.analyze({...F.start,a:'direct',b:'direct',lineage:'separate',reportB:'clear'});
      assert.deepEqual(lateOnly.map(r=>r.id),['local','pause','active']);
      const both = F.match(lateOnly,{rawB:'10'});
      assert.deepEqual(both.map(r=>r.id),['pause','active']);
      assert.equal(F.predictions(both,'auditA').guaranteed,1);
      assert.equal(F.predictions(both,'rawB').guaranteed,0);
      assert.equal(F.match(both,{auditA:'schedule'})[0].id,'pause');
      assert.equal(F.match(both,{auditB:'reduction'})[0].id,'active');
      const silent = F.analyze({...config,a:'closed',b:'closed',reportA:'withheld',reportB:'withheld'});
      assert.equal(F.unique(silent.map(r=>r.id)).length,6);
      assert.equal(F.predictions(silent,'auditA').guaranteed,0);
    """)


def test_inverse_consistency_worst_case_and_empty_set():
    check("""
      for (const a of Object.keys(F.reports)) for (const b of Object.keys(F.reports)) {
        const sample = F.analyze({...config,reportA:a,reportB:b});
        for (const key of Object.keys(F.checks)) {
          const result = F.predictions(sample,key);
          const counts = result.possible.map(x=>F.unique(F.match(sample,{[key]:x}).map(r=>r.id)).length);
          assert.equal(result.guaranteed, sample.length ? result.live-Math.max(...counts) : null);
          assert.equal(result.live,F.unique(sample.map(r=>r.id)).length);
        }
      }
      const invalid = {...config,a:'closed',reportA:'hit'};
      assert.equal(F.analyze(invalid).length,0);
      assert.throws(()=>F.freeze(invalid,'test','rawB','now'));
      assert.throws(()=>F.analyze({...config,a:'invented'}));
      assert.throws(()=>F.match(rows,{rawB:'not-a-reading'}));
    """)


def test_scenario_label_does_not_change_paths_or_forecasts():
    check("""
      const left = F.freeze(F.start,'AGPI','rawB','now');
      const right = F.freeze(F.start,'NHI','rawB','now');
      assert.deepEqual(left.paths,right.paths);
      assert.deepEqual(left.predictions,right.predictions);
      assert.equal(F.predictions(left.paths,'rawB').live,4);
      assert.equal(F.match(left.paths,{rawB:'any'}).length,left.paths.length);
      assert.equal(F.match(left.paths,{rawB:'1?'}).length,0);
    """)


def test_reporting_order_changes_distinguishability_without_an_agent():
    check("""
      const [steady,pause] = F.orderTest('steady','pause');
      assert.equal(steady.selectFirst,'hit');
      assert.equal(pause.selectFirst,'clear');
      assert.equal(steady.compressFirst,'ambiguous');
      assert.equal(pause.compressFirst,steady.compressFirst);
      const [a,b] = F.orderTest('pause','active');
      assert.deepEqual(a,b);
    """)


def test_pinned_spin_example_and_grouped_control():
    check("""
      const D2 = F.spinDistanceSquared;
      assert.ok(Math.abs(D2('ABABABAAB') - 243/256) < 1e-12);
      assert.ok(Math.abs(D2('AB') - 3/4) < 1e-12);
      assert.equal(D2('AAAAABBBB'),0);
      for (const invalid of ['','C','A'.repeat(10)]) assert.throws(()=>D2(invalid));
    """)


def test_conditioned_forecasts_keep_joint_paths_and_copy_input():
    check("""
      const prior = {key:'rawB',outcome:'10'};
      const experiment = {...F.start,a:'direct',lineage:'separate',reportB:'clear',b:'raw',prior};
      const packet = F.freeze(experiment,'unknown','auditA','now');
      prior.outcome = '00';
      assert.equal(packet.assumptions.prior.outcome,'10');
      assert.deepEqual(packet.paths.map(r=>r.id),['pause','active']);
      assert.deepEqual(F.analyze(experiment).map(r=>r.id),['local']);
      assert.equal(F.predictions(packet.paths,'auditB').guaranteed,0);
      assert.deepEqual(F.analyze(packet.assumptions),packet.paths);
    """)


def test_source_opacity_is_shared_across_institutions():
    check("""
      const experiment = {...config,a:'direct',b:'direct',sourceLog:'any'};
      const paths = F.analyze(experiment);
      for (const path of paths) {
        assert.equal(path.auditA,path.auditB);
        assert.equal(path.auditA==='unavailable', path.sourceLog==='opaque');
      }
      const opaque = F.analyze({...experiment,sourceLog:'opaque'});
      const pair = opaque.filter(r=>['pause','active'].includes(r.id));
      for (const key of Object.keys(F.checks))
        assert.equal(F.predictions(pair,key).guaranteed,0);
      assert.equal(F.analyze({...config,sourceLog:'any'}).length,384);
    """)
