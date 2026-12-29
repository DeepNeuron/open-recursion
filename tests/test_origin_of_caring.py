"""Isolated replays of the finite preservation model."""
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parents[1] / "research/parallax/origin_of_caring"


def run(script):
    subprocess.run([sys.executable, "-c", script], cwd=HERE, check=True)


def test_all_records_and_controls(tmp_path):
    output = tmp_path / "rules.csv"
    result = subprocess.check_output([sys.executable, "census.py", output], cwd=HERE)
    assert result == (HERE / "census.json").read_bytes()
    assert output.read_bytes() == (HERE / "rules.csv").read_bytes()
    assert len(output.read_text().splitlines()) == 513


def test_directions_and_prefix_bounds():
    run("""
from census import census
report, rows = census()
assert report['pure_preserve'] == [[0,246]]
assert report['pure_lock'] == [[1,144]]
for i, ceiling in enumerate((0,384,576,672)):
    s = report['depths'][i]
    assert s['max_preserve'] == s['max_lock'] == ceiling
    assert s['pooled'][0] == s['pooled'][1]
    assert sum(s['pooled']) == 512*672
    assert [r[2+3*i] for r in rows].count(672) == int(i == 3)
""")


def test_complement_involution_for_every_rule_and_word():
    run("""
from process import pulse
from itertools import product
for t in range(256):
    twin = 255 ^ (((t & 15) << 4) | (t >> 4))
    for depth in range(1,5):
        for seq in product((0,1),repeat=depth):
            assert pulse(0,t,seq) + pulse(1,twin,seq) == 1
""")


def test_yoked_and_unaffordable():
    run("""
from process import choose
for t in range(256):
    for start in range(2):
        for d in range(2):
            assert choose(start,t,[(1,0,1)]*2,d) == (d,1)
            assert choose(start,t,[(0,1,0),(0,0,0)],d,0) == (d,0)
""")


def test_hidden_input_collision():
    run("""
from process import preview
for prefix in [(0,), (0,1), (0,1,2)]:
    assert preview(8,prefix) == preview(0,prefix)
assert preview(8,(3,)) != preview(0,(3,))
""")
