"""Regression and corruption controls for the matched-pair benchmark."""
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1] / 'research' / 'nano-recursion' / 'v1.2'


def run(code):
    subprocess.run([sys.executable, '-c', code], cwd=ROOT, check=True)


def test_sources_and_membership():
    run("""
from audit import *
rows = build(full=False)
assert len(rows) == 218 and render(rows) == (ROOT / 'pairs.txt').read_text()
data = json.loads((ROOT / 'strata.json').read_text())
for (idx, pos, a, b, s), case in zip(rows, data['cases'], strict=True):
    assert case['source'] == idx
    assert [i for i in CELLS if a[i] != b[i]] == [pos]
    assert a[pos] == s[pos] != b[pos] != '0'
    for name, hidden in [('review', False), ('singles', True)]:
        x, m = singles(a, hidden)
        y, n = singles(b, hidden)
        assert case[name] == [x, y, m, n]
assert sum(c['review'][:2] == ['stall']*2 for c in data['cases']) == 212
assert sum(c['singles'][:2] == ['stall']*2 for c in data['cases']) == 19
""")


def test_strongest_controls():
    run("""
from challenge import *
from audit import hall, exact
cases = json.loads((ROOT / 'strata.json').read_text())['cases']
survivors = [c['source'] for c in cases if c['hall'] == ['stall']*2]
assert survivors == [44, 52, 136, 221, 405, 411, 473]
for idx, _, a, b, _ in build(False):
    if idx in survivors:
        exact(a, 1)
        exact(b, 0)
        assert hall(a) == matching(a) == hall(b) == matching(b) == 'stall'
        assert matching(a, True) == 'stall'
        assert matching(b, True) == ('fail' if idx == 405 else 'stall')
""")


def test_bad_witness_wrong_clue_and_multi_solution():
    run("""
from audit import *
_, pos, p, s, d = (ROOT / 'sources.txt').read_text().splitlines()[44].split()
i = int(pos)
for args in [(p, s, i, s[i]), (p, s, i, '0'), (p, s, -1, d),
             (p, '1'*81, i, d), (insert(p, i, s[i]), s, i, d)]:
    try:
        twins(*args)
    except ValueError:
        continue
    raise AssertionError(args)
exact('0'*81, 2)
exact('11' + '0'*79, 0)
exact(s, 1)
""")


def test_blinded_score_coverage():
    run("""
from challenge import *
rows = build(False)
boards = inputs(rows, 21)
neg = {row[3] for row in rows}
assert score(rows, boards, [float(b in neg) for b in boards]) == [218, 0, 0]
assert score(rows, boards, [float(b not in neg) for b in boards]) == [0, 0, 218]
assert score(rows, boards, [b.count('0') for b in boards]) == [0, 218, 0]
for xs in [[0]*435, [float('nan')]*436, [float('inf')]*436]:
    try:
        score(rows, boards, xs)
    except ValueError:
        continue
    raise AssertionError('bad score accepted')
""")
