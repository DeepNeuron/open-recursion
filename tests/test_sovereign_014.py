"""Sovereign-14. Audit by brute force, independent of the counting shortcut."""
import json
from itertools import combinations, product

from research.sovereign_014.audit import (
    ROOT, audit_grid, calibration, challenges, discover, encode, orbit, run,
)


def test_replay():
    assert json.loads(json.dumps(run())) == json.loads((ROOT / "report.json").read_text())


def test_direct_partition():
    rows = list(audit_grid())
    assert len(rows) == 2166 and len(set(rows)) == 1083
    full = discover(calibration())[1]
    short = discover(calibration(), compressed=True)[1]
    assert len(full) == 3 and len(short) == 2
    values = [(encode(full, row), encode(short, row)) for row in rows]
    # Direct test of affine chart membership. No orbit() or class histogram.
    for (i, (a, b, c)), (j, (d, e, f)) in combinations(enumerate(rows), 2):
        same = ((d-a == e-b == f-c) or (d+a == e+b == f+c))
        assert (values[i][0] == values[j][0]) == same
        assert (values[i][1] == values[j][1]) == same


def test_proof_bridge():
    # Compare the solver's actual coefficient rows to the expanded Lean rows.
    assert discover(calibration(), compressed=True) == (7, (
        (0, 0, 0, 0, 1, -1, -2, 2, 0),
        (0, 0, 0, 1, 0, -1, -2, 0, 2)))
    discover_cached = discover(calibration(), compressed=True)[1]
    for a, b, c in product((-10**40, -1, 0, 4, 10**40), repeat=3):
        u, v = b-a, c-b
        assert encode(discover_cached, (a, b, c)) == (u*u-(u+v)**2, u*u-v*v)


def test_calibration_order_and_duplicate_invariance():
    pairs = list(calibration())
    assert len(pairs) == 54
    assert discover(pairs) == discover(reversed(pairs + pairs))


def test_no_constant_win():
    r = run()
    for k in ('constant', 'linear only', 'one false pair', 'both step lengths'):
        assert r[k]['merges'] > 0 and r[k]['splits'] == 0
        x, y = r[k]['merge']
        assert orbit(x) != orbit(y)
    for k in ('no mirror pairs', 'no shift pairs', 'stationary calibration'):
        assert r[k]['splits'] > 0
        x, y = r[k]['split']
        assert orbit(x) == orbit(y)


def test_canaries():
    cases = challenges()
    assert json.loads(json.dumps(cases)) == json.loads((ROOT / "motion.ecanary.json").read_text())
    assert {r['name'] for r in cases if r['wrong']} == {
        'unit change', 'time reversal', 'clipping', 'frame drift', 'independent offsets'}
    assert all(r['wrong'] == (r['with_disclosure'] == 'withhold') for r in cases)


def test_bad_link_is_a_silent_collapse():
    basis = discover([*calibration(), ((0, 0, 0), (0, 1, 2))])[1]
    assert all(encode(basis, a) == encode(basis, b) for a, b in calibration())
    assert len({encode(basis, (0, k, 2*k)) for k in range(10)}) == 1
