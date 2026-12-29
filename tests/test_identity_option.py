"""Regression tests on the frozen decision experiment and the separate valence model."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parents[1] / "research/parallax/identity_option"


def run(script):
    subprocess.run([sys.executable, "-c", script], cwd=HERE, check=True)


def test_external_draw_and_offline_replay():
    assert sha256((HERE / "draw.json").read_bytes()).hexdigest() == (
        "38cb192a8bf90634bbca7922de40b54c5167c6d85bd1951c2c325091fd26614a")
    got = subprocess.check_output([sys.executable, "audit.py"], cwd=HERE)
    assert got == (HERE / "report.json").read_bytes()


def test_evidence_does_not_contain_new_instrument_or_context_index():
    run("""
from freeze import *
assert len(BALANCED) == 35 and len(PAIRS) == 28
for z in BALANCED:
    clean = [(i, j, same(z, i, j)) for i, j in PAIRS]
    assert retain(clean) == z == retain(clean[::-1])
    for r in range(8):
        old = evidence(z, r)
        assert sorted((i,j) for i,j,_ in old) == list(PAIRS)
        assert all(type(y) is bool for _,_,y in old)
        assert retain(old[:0]) == BALANCED[0]
""")


def test_complement_and_prior_shift():
    run("""
from audit import *
for m in BALANCED:
    for k in KINDS:
        for t in TRIPLES:
            assert gross(m,k,t) == gross(255^m,k,t)
            gain = gross(m,k,t) - gross(255,k,t)
            assert gain == (4 if k == 'act' else 8)*inside(t,m)
r = report()
assert r['comparisons'] == 128*56*2
for v in r['exact'].values():
    assert v['null']['vs_uniform'] == 0
    assert v['within']['vs_uniform'] == -6*v['cross']['vs_uniform']
assert r['exact'][28]['cross']['vs_uniform'] < 0
assert r['realized']['past28']['all']['net'] == F(18,5)
""")


def test_valence_dissociations_and_shams():
    run("""
from valence import *
assert loop(0) == (0,0,0) and loop(1) == (0,0,1)
v = panel()
assert v['counts'] == dict(total=48, gate=6, outside=42, signed=16,
                           signed_inside=2, signed_outside=14)
assert {r['observed'] for r in v['live_witnesses']} == {'approach','avoid','unresolved'}
for sign in (-2,0,2):
    assert infer(lambda d,s: choose(sign,d,s,False)) == 'unresolved'
attacks()
""")


def test_refuse_local_resampling():
    r = subprocess.run([sys.executable, "reveal.py"], cwd=HERE, env={},
                       capture_output=True)
    assert r.returncode != 0 and not r.stdout
