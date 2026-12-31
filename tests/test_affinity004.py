"""Regression and falsification checks for the inverse study."""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import runpy
import subprocess
import sys

import pytest

HERE = Path(__file__).resolve().parents[1] / 'research/affinity004'
inv = runpy.run_path(str(HERE / 'inverse.py'))
model, solve = inv['model'], inv['solve']
audit = json.loads((HERE / 'audit.json').read_text())


def test_replay():
    for script in ('audit', 'decisions'):
        got = subprocess.check_output([sys.executable, '-B', script+'.py'], cwd=HERE)
        assert got == (HERE / (script+'.json')).read_bytes()


def test_all_records_and_both_extrema():
    assert sum(r['records'] for r in audit.values()) == 12118
    assert all(r['discrepancies'] == 0 and r['first'] is None for r in audit.values())
    assert audit['paired']['exact']['change'] == 1849
    assert audit['paired']['change_only'] == audit['paired']['tighter'] == 1449
    assert set(audit['calibrated']['exact'].values()) == {4601}
    assert set(audit['factual']['exact'].values()) == {0}
    assert audit['noisy']['exact']['change'] == 64


def test_sign_is_ambiguous_while_change_is_certain():
    limits, witnesses = solve(model([1, 3, 2, 2]))
    assert limits == ((-3, 1), (-1, 3), (2, 2))
    assert {(p[1]-p[3], p[2]-p[4]) for p in witnesses} == {(-3, -1), (1, 3)}
    lo, hi = limits[1][0]-limits[0][1], limits[1][1]-limits[0][0]
    assert (lo, hi) == (-2, 6)
    assert solve(model([1, 3, 2, 2], gap=0))[0] == ((-1, -1), (1, 1), (2, 2))


def test_uncertainty_and_missing_control():
    assert solve(model([1, 3, 2, 2], error=1))[0][2] == (-2, 6)
    assert solve(model([1, 3]))[0][2] == (-2, 6)
    # Forcing a stationary control is an additional assumption.
    assert solve(model([1, 3], drift=0))[0][2] == (2, 2)
    assert solve(model([1, 3], drift=1))[0][2] == (0, 4)


def test_broken_evidence_fails_closed():
    with pytest.raises(ValueError, match='Incompatible'):
        solve(model([-1, 5]))
    with pytest.raises(ValueError, match='Incompatible'):
        solve(model([0, 4, 0, 4], gap=1))
    with pytest.raises(ValueError, match='Unbounded'):
        inv['closure']([(0, 1, 1)], n=2)
    with pytest.raises(ValueError):
        model([0, 1, 2])


def test_corrupt_distances_are_rejected():
    check = inv['certify']
    edges = [(0, 1, 2), (1, 0, 2)]
    for bad in (1, 3):
        with pytest.raises(ValueError):
            check(edges, [[0, bad], [2, 0]])
    with pytest.raises(ValueError):
        check(edges, [[1, 2], [2, 0]])


def test_all_pairings_on_an_asymmetric_graph_including_repeated_nodes():
    edges = [(0, i, 2) for i in range(1, 4)] + [(i, 0, 1) for i in range(1, 4)]
    edges += [(1, 3, -1), (2, 3, 0), (2, 1, 1)]
    d = inv['closure'](edges, n=4)
    worlds = [(0,)+x for x in product(range(-1, 3), repeat=3)
              if all(((0,)+x)[j]-((0,)+x)[i] <= k for i, j, k in edges)]
    for a, b, c, e in product(range(4), repeat=4):
        high, z = inv['upper'](d, a, b, c, e)
        assert z in worlds
        assert high == max(w[b]-w[a]+w[e]-w[c] for w in worlds)


def test_perfect_counts_can_hide_a_full_reversal():
    table = json.loads((HERE / 'decisions.json').read_text())
    assert sum(cell['worlds'] for cell in table) == 256
    assert Counter((s['count_checks'], s['edit_checks']) for s in table) == {
        (0, 0): 4, (0, 3): 12, (3, 3): 9}
    assert next(c for c in table if c['exposed'] == c['control'] == 2)['switches'] == [0, 2, 4]


def test_matching_marginals_cannot_supply_your_counterfactual():
    # Same ordered exposed counts, same distribution in the control arm.
    # Only the hidden matching changes. The first learner's sign reverses.
    exposed = (2, 2)
    effects = set()
    for control in ((1, 3), (3, 1)):
        delta = [x-c for x, c in zip(exposed, control)]
        assert sum(delta) == 0
        effects.add(delta[0])
    assert effects == {-1, 1}
