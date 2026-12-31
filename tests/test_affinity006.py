"""Transfer assumptions, ambiguity and exception tests for Affinity VI."""
from itertools import product
import json
from pathlib import Path
import runpy
import subprocess
import sys

import pytest

HERE = Path(__file__).resolve().parents[1] / 'research/affinity006'
api = runpy.run_path(str(HERE / 'transport.py'))
solve, predict = api['solve'], api['predict']


def test_replay():
    got = subprocess.check_output([sys.executable, '-B', 'audit.py'], cwd=HERE)
    assert got == (HERE/'audit.json').read_bytes()
    audit = json.loads(got)
    rows = audit['regimes']
    assert sum(r['records'] for r in rows.values()) == 134144
    assert all(not r['set_errors'] and r['first'] is None for r in rows.values())
    assert rows['margins']['control_only'] == 200
    assert rows['margins']['criterion_errors'] == rows['joint']['criterion_errors'] == 0
    assert rows['joint']['both'] == rows['joint']['records'] == 21504
    assert rows['joint_one']['control'] == rows['margins_one']['control'] == 0
    assert audit['lost_gain_identification'] == {'joint': 17632, 'margins': 13782}


def test_zero_net_can_conceal_a_complete_reversal():
    worlds = solve(6, 3, 3, 3, '0011', '0101')
    assert [w['gains'] for w in worlds] == list(range(4))
    assert all(w['net'] == 0 and w['losses'] == w['gains'] for w in worlds)
    for x in range(4):
        assert solve(6, 3, 3, 3, '0011', '0101', x) == [worlds[3-x]]


def test_exposure_itself_can_resolve_overlap():
    # XOR outcome fixes the joint count via e = a+b-2x.
    assert solve(6, 3, 3, 2, '0001', '0110') == [
        dict(control=2, net=0, gains=2, losses=2, retained=0, neither=2)]
    with pytest.raises(ValueError):
        solve(6, 3, 3, 3, '0001', '0110')


def test_one_exception_changes_sign_and_joint_feasibility():
    worlds = solve(6, 3, 3, 3, '0011', '0101', 3, True)
    assert {(w['control'], w['gains']) for w in worlds} == {(2, 1), (3, 0), (4, 0)}
    assert {w['net'] for w in worlds} == {-1, 0, 1}
    # Control=4 and gains=1 cannot be combined even though both occur separately.


def test_surviving_direction_and_impossible_double_edit():
    worlds = solve(6, 0, 0, 6, '0000', '1111', 0, True)
    assert {w['net'] for w in worlds} == {5, 6}
    with pytest.raises(ValueError):
        solve(6, 0, 0, 4, '0000', '1111', 0, True)


def test_zero_size_cannot_invent_an_exception():
    assert predict(0, 0, 0, '0101', '1110', 0, True) == {(0, 0, 0)}


def test_calibration_extremes_and_possible_counts():
    for n in range(5):
        for a, b in product(range(n+1), repeat=2):
            for e, c, g in predict(n, a, b, '0110', '1001', exception=True):
                assert 0 <= g <= e <= n and 0 <= c+g-e <= c <= n-g


@pytest.mark.parametrize('args', [
    (2, 3, 1, 1, '0000', '0101'), (2, 1, 1, 1, '0121', '0101'),
    (2, 1, 1, 1, '00', '0101'), (2, 2, 1, 1, '0000', '0101', 0),
    (2, 2, 1, 1, '0000', '0101', 2), (True, 0, 0, 0, '0000', '0101'),
    (2, 1, 1, -1, '0000', '0101')])
def test_invalid(args):
    with pytest.raises(ValueError):
        solve(*args)
