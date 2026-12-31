"""Independent checks on the geometry, routing and missed-alarm boundary."""
import json
from itertools import combinations
from pathlib import Path

from research.hephaestus004 import detector as d


def test_report():
    report = d.report()
    assert json.loads(json.dumps(report)) == json.loads(
        Path(d.__file__).with_name('report.json').read_text())
    assert (report['triples'], report['assignments']) == (35, 588)
    for menu, expected, counts in [
        ('single', (16, 256, 16), (4704, 864)),
        ('extended', (4, 64, 17), (5376, 1248)),
    ]:
        w = report[menu]
        assert (w['triples'], w['assignments'], w['cost']) == expected
        assert w['counts'] == dict(clean=224, alarm=counts[0], unchanged=672,
                                   missed=0, majority_wrong=counts[1])


def test_geometry_and_original_controls():
    # Derive the lines without using the separation catalogue.
    lines = {frozenset((i, j, i ^ j)) for i, j in combinations(range(1, 8), 2)}
    assert lines == {frozenset(d.positions(m)) for m in d.LINES}
    for design in d.designs():
        _, rows, targets, route = design
        sets = [set(d.positions(m)) for m in rows]
        state = [{i} for i in range(8)]
        for c, t in route:
            assert state[c] == {c}
            state[t] ^= state[c]
        assert [state[t] for t in targets] == sets
        for extra in ((), d.DOUBLE):
            shifts = set(d.SINGLE + extra)
            assert d.passes(design, extra) == (
                not set.intersection(*sets) and shifts <= set.union(*sets))


def test_aliases():
    pool = list(d.designs())
    for extra, bad_shift in [((), 6), (d.DOUBLE, 7)]:
        winner = min(w for w in pool if d.passes(w, extra))
        _, rows, targets, route = winner
        assert d.audit(winner, (3, 5, 6, 7))['missed'] == 192
        assert d.decode(rows, targets, 1 ^ bad_shift, d.run(1, route)) == 1


def test_joint_failure_looks_clean():
    _, rows, targets, route = min(w for w in d.designs() if d.passes(w, d.DOUBLE))
    # Strong winner. One source flip plus a two-output fault in gate one
    # converts a real A into exactly the clean record from B at sites 1,2.
    mask = sum(map(d.bit, targets))
    faulty = (1 ^ 2, d.run(1, route, (34, 0, 0, 0, 0, 0)) & mask)
    assert faulty == (d.check(3), d.run(3, route) & mask)
    assert d.decode(rows, targets, *faulty) == 1


def test_all_compressed_tag_collisions():
    for a, b in combinations(range(1, 8), 2):
        x = d.bit(a)
        y = x | d.bit(a ^ b)
        assert x in d.A and y in d.B and (x ^ y).bit_count() == 1
        assert (d.check(x), d.check(y)) == (a, b)
