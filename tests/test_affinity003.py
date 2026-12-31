"""Checks for late goals, counterexamples, exact advice codes and replay."""
from itertools import combinations, permutations, product
from math import factorial
from pathlib import Path
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parents[1] / 'research/affinity003'
DATA = json.loads((HERE / 'census.json').read_text())
LESSONS = json.loads((HERE / 'lessons.json').read_text())
BUTTONS = range(4)


def test_exact_replay():
    for job in ('census', 'lessons'):
        got = subprocess.check_output([sys.executable, '-B', job+'.py'], cwd=HERE)
        assert got == (HERE / (job+'.json')).read_bytes()


def test_minimax_totals():
    assert DATA['feasible'] == 37823 and DATA['distinct_families'] == 7443
    assert DATA['comparisons'] == 151292 and DATA['mismatches'] == 0
    assert DATA['first'] is None
    for k in range(1, 5):
        row = DATA['targets'][str(k)]
        assert row['complete'] == 4-k
        assert sum(x['matrices'] for x in row['histogram']) == DATA['feasible']
        assert row['savings'] == (264 if k == 1 else 0)


def test_suffix_code():
    for q, row in enumerate(DATA['advice']):
        assert row['wrong'] == 0
        assert row['messages'] == row['minimum'] == factorial(4-q)
        assert row['capacity'] * row['minimum'] == 24


def test_fixed_and_conditional_second_probe():
    rows = DATA['targets']['1']['witness']['rows']
    ws = [w for w in permutations(BUTTONS)
          if all(mask & (1 << y) for mask, y in zip(rows, w))]
    assert len(ws) == 8
    for i, j in combinations(BUTTONS, 2):
        assert len({(w[i], w[j]) for w in ws}) < 8
    # Probe C. Follow with B only if C reaches output 2 (zero based).
    assert len({(w[2], w[1 if w[2] == 2 else 0]) for w in ws}) == 8


def test_pairwise_is_not_joint():
    # Two acceptable outputs on three buttons. Every pair can agree.
    safe = [set(range(3)) - {bad} for bad in range(3)]
    assert all(a & b for a, b in combinations(safe, 2))
    assert not set.intersection(*safe)


def test_all_supplementary_covers():
    expected = [[24, 6, 2, 1], [12, 3, 1, 1], [3, 1, 1, 1], [1, 1, 1, 1]]
    checks = 0
    for k in range(1, 5):
        for q, cell in enumerate(LESSONS[str(k)]):
            r = 4-q
            assert cell['wrong'] == 0
            checks += cell['decisions']
            assert len(cell['sheets']) == cell['messages'] == expected[k-1][q]
            assert (cell['messages']-1)*cell['max_per_leaf'] < factorial(r)
            # Each remaining wiring needs ONE sheet that handles all goals.
            goals = list(combinations(range(r), k))
            for w in permutations(range(r)):
                assert any(len(sheet) == len(goals) and
                           all(w[a] in g for a, g in zip(sheet, goals))
                           for sheet in cell['sheets'])
    assert checks == 1440


def test_free_knowledge_of_motion_can_hide_command():
    for s, m, x, t in product([0, 1], repeat=4):
        public = (x ^ s) ^ m
        assert public == (x ^ (1-s)) ^ (1-m)
        assert (x ^ m) != (x ^ (1-m))
        assert (t ^ public ^ (x ^ s)) ^ m == t
        assert (t ^ (x ^ m) ^ x) ^ m == t


def test_unstable_wiring_breaks_the_inference():
    # The same observation may be followed by either future orientation.
    for prior in (0, 1):
        observed = prior ^ 0
        for desired in (0, 1):
            command = desired ^ observed
            assert {command ^ future for future in (0, 1)} == {0, 1}
