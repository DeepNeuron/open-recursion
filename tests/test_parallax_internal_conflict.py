import json
from pathlib import Path

from research.parallax.internal_conflict import census as c


def test_frozen_totals():
    expected = json.loads(Path(c.__file__).with_name('counts.json').read_text())
    assert c.summary() == expected
    assert expected['policies']['total'] == 16**4
    assert expected['policies']['state_without_natural'] == 8**4 - 2**4
    assert expected['policies']['natural_only_external'] == 4**4 - 2**4


def test_routes_and_offset():
    cases = {i: row for i, *row in c.policies() if i < 16}
    assert cases[10] == [1, 1, 1, 0, 0, 0]  # state
    assert cases[12] == [1, 0, 0, 1, 1, 0]  # environment
    assert cases[6] == [0, 1, 2, 1, 2, 1]   # exclusive or
    assert cases[8] == [1, 0, 1, 0, 1, 1]   # joint gate
    for i, row in cases.items():
        assert row[:-1] == [2 if n == 1 else 1 if n == 2 else 0 for n in cases[15-i][:-1]]
        assert row[-1] == cases[15-i][-1]


def test_partial_identification():
    for n, pool in c.partial_tables():
        observed = [(n // 3**i) % 3 != 0 for i in range(4)]
        assert pool.bit_count() == 2**observed.count(False)
        for i, j in c.PAIRS:
            effects = {((k >> j) & 1) - ((k >> i) & 1) for k in range(16) if pool & (1 << k)}
            assert (len(effects) == 1) == (observed[i] and observed[j])


def test_time_accounting():
    assert c.stats([0, 1, 0, 1, 1, 0, 0]) == (6, 4, 2, 2, 3, 1)
    for k, t, flips, up, down, dwell, stable in c.traces():
        assert up + down == flips and down - up == k % 2
        assert stable == t - k.bit_length()
        assert dwell == k.bit_count()
    for t, start, n, lo, hi, pool in c.gaps():
        assert pool == c.mask(range(lo, hi+1, 2))
        assert lo % 2 == start and hi <= t
        if n == 0:
            assert lo == start and hi == t - (t-start) % 2


def test_unpaired_geometry():
    for n, a, b, lo, hi, pool in c.populations():
        assert lo == abs(a-b)
        assert hi == min(a+b, 2*n-a-b)
        assert pool == c.mask(range(lo, hi+1, 2))
