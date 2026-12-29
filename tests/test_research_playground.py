"""Regression checks for the browser-only combined lab."""
import json
from html.parser import HTMLParser
import shutil
import subprocess

import pytest

from calibration.hermes_desk.p014.benchmark import CASES, render
from playground.research.build import ROOT, build


def test_static_bundle(tmp_path):
    out = tmp_path / "public"
    build(out)
    assert "/* DATA */null" not in (out / "feeds.html").read_text()
    assert not (out / "benchmark/parallax/live").exists()

    class Links(HTMLParser):
        def handle_starttag(self, tag, attrs):
            for key, path in attrs:
                if key not in ("href", "src") or path.startswith(("https:", "#", "data:")):
                    continue
                dest = (self.base / path.split("#")[0]).resolve()
                assert dest.is_relative_to(out.resolve()) and dest.is_file(), dest

    for page in out.rglob("*.html"):
        links = Links()
        links.base = page.parent
        links.feed(page.read_text(encoding="utf-8"))


@pytest.mark.skipif(not shutil.which("node"), reason="requires node")
def test_visible_cases_and_exact_paths():
    js = """
    const assert = require('node:assert/strict');
    const {trace,feeds,shipping,cube}=require('./playground/research/lab.js');
    assert.equal(trace(true),2);
    assert.equal(trace(false),4);
    assert.deepEqual(shipping(false).answers, shipping(true).answers);
    assert.deepEqual(shipping(false).scores,[2,3]);
    assert.deepEqual(shipping(true).scores,[3,2]);
    for(const bits of [4,8]){
      const limit=bits===4?50:100;
      const initial=cube(bits,0);
      assert.equal(initial.values.filter(x=>Math.abs(x)===1).length,bits===4?4:32);
      for(let j=-limit;j<=limit;j++){
        const t=j/100, result=cube(bits,t);
        assert.equal(result.violations,0);
        initial.values.forEach((v,i)=>{
          if(Math.abs(v)===1) assert.equal(result.values[i],v);
        });
        const drop=bits===4?128*t**4/(1+4*t*t)**2:t**4/(1+t*t/2)**2;
        assert.ok(Math.abs(initial.ratio-result.ratio-drop)<1e-11);
        if(bits===4) assert.equal(cube(bits,t,false).violations,j===0?0:2);
      }
    }
    console.log(JSON.stringify([feeds,shipping(true).key]));
    """
    feeds, key = json.loads(subprocess.check_output(["node", "-e", js], cwd=ROOT))
    rows, routes = render(next(c for c in CASES if c[0] == "hidden-1"), "faults")
    assert feeds == [[r.upper(), q.closing - q.opening, q.receipt]
                     for q, r in zip(rows, routes, strict=True)]
    policy = json.loads((ROOT / "integrations/inspect_ai/shipping.json").read_text())
    assert key == [case["expected"] for case in policy["cases"]]
