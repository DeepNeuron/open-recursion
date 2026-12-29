from itertools import product
from pathlib import Path
import json

from research.parallax.reason_causality import experiment as e


def test_complete_grids():
    frozen = Path(e.__file__).with_name("counts.json")
    assert json.loads(frozen.read_text()) == json.loads(json.dumps(e.summary()))
    assert len(list(e.mechanisms())) == 4096
    assert len(list(e.partial())) == 27
    assert len(list(e.timing())) == 225


def test_direction_and_backup():
    for a in (0, 1):
        assert set(e.TABLES[a]) == set(range(8))
        for code, table in e.TABLES[a].items():
            assert table[3*a] == a
            p, q, faithful = e.properties(a, code)
            assert p == bool(code & 1)
            assert q == (bool(code & 2) != bool(code & 4))
            assert faithful == (code == 5)
        assert e.properties(a, 4) == (False, True, False)
        assert e.properties(a, 6) == (False, False, False)
        assert e.properties(a, 3) == (True, True, False)


def test_partition_transport_and_every_mask():
    seen = set()
    for labels, mask, n in e.designs():
        free = {(b, j) for b in labels for j in range(3)}
        for c, b in enumerate(labels):
            for j in range(3):
                if mask & (1 << (3*c+j)):
                    free.discard((b, j))
        assert n == 2**len(free)
        seen.add((labels, mask))
    assert len(seen) == 15*4096


def test_all_partial_panels_and_fact_complements():
    for n, survivors, classes in e.partial():
        assert survivors.bit_count() == 2**sum((n//(3**i)) % 3 == 0 for i in range(3))
        assert classes != 0
        for k in range(8):
            assert e.properties(0, k) == e.properties(1, k)
            if survivors & (1 << k):
                assert classes & (1 << (0, 2, 1, 2, 1, 3, 0, 2)[k])


def test_strict_time_and_equal_ticks():
    rows = {(a,b,c,d): v for a,b,c,d,v in e.timing()}
    for a,b,c,d in product(range(5), repeat=4):
        if a <= b and c <= d:
            assert rows[a,b,c,d] == (1 if b < c else 0 if a >= d else 2)
