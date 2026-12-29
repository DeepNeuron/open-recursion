"""Regression and falsification checks for the four frozen encoders."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

HERE = Path(__file__).resolve().parents[1] / "research/parallax/irreversibility"


def run(code):
    subprocess.run([sys.executable, "-c", "from economy import *\n" + code],
                   cwd=HERE, check=True)


def test_replay_and_negative_controls():
    raw = subprocess.check_output([sys.executable, "economy.py"], cwd=HERE)
    assert raw == (HERE / "report.json").read_bytes()
    r = json.loads(raw)
    assert r["draw"]["commit"] == "a213af87cff58622e511b87143aee655890eaa72"
    assert (r["draw"]["rank"], r["draw"]["run"]) == (10968, 52443897313)
    assert r["net_histograms"]["option"] == r["net_histograms"]["ab_control"]
    c = r["controls_gross_net_reads"]
    assert c["late"] == c["unavailable"]
    assert c["late"]["dormant"] == [0, -192, 0]
    assert c["free"]["dormant"] == [512, 320, 32]
    assert {t[0] for t in c["useless"].values()} == {0}
    assert {t[0] for t in c["universal"].values()} == {512}
    assert c["aligned"]["option"][1] > c["aligned"]["present"][1]
    assert c["contrary"]["option"][1] < c["contrary"]["present"][1]


def test_joint_observation_collision_and_unauthorized_index():
    run("""
from direct import evaluate
rows, draw = evidence()
f = draw['f']
assert rows[0]['present'] == rows[2]['present']
assert (0 ^ int(f[0])) == (1 ^ int(f[2]))
assert evaluate(rows, 'present', f)[0] == 0
# Deliberately leak a stable key. This violates the encoder contract.
for i, row in enumerate(rows):
    row['present'][0] = f'{i:04b}'
assert evaluate(rows, 'present', f)[0] == 512
""")


def test_bounded_read_and_ties():
    run("""
from direct import evaluate
rows, draw = evidence()
part = partition(rows, 'dormant')
f = '1000000001111111'
for price in range(9):
    for law in [f, draw['f']]:
        s = score(part, law, price)
        g,n,r = evaluate(rows, 'dormant', law, price)
        assert (512-s['regret'], s['net'], s['reads']) == (g,n,r)
assert score(part, f, 4)['reads'] == 0
assert score(part, f, 3)['reads'] == 32
assert score(part, draw['f'], 7)['reads'] == 0
""")


@pytest.mark.parametrize("mutation", [
    "rows[0]['dormant'][1] = '111'",
    "rows[1]['dormant'][0] = '00'",
    "rows[8]['dormant'][0] = '0'",
])
def test_reject_changed_memory(mutation):
    run("rows,_ = evidence()\n" + mutation + """
try:
    partition(rows, 'dormant')
except ValueError:
    pass
else:
    raise AssertionError('accepted a changed record')
""")


def test_every_collision_can_be_separated_by_a_balanced_probe():
    run("""
for i in range(16):
    for j in range(i+1,16):
        chosen = [i] + [k for k in range(16) if k not in (i,j)][:7]
        assert len(set(chosen)) == 8 and j not in chosen
        assert (1 ^ int(i in chosen)) == (0 ^ int(j in chosen))
""")
