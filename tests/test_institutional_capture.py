"""Controls for SOVEREIGN III. All schedules are synthetic."""
from itertools import product
import json
from pathlib import Path

from research.parallax.institutional_capture import calendar_oracle as c


def test_registered_grids():
    assert c.replay() == json.loads(Path(c.__file__).with_name("counts.json").read_text())


def test_equal_every_day_and_equal_final_service():
    assert c.panels() == {"docket_rows": 1152, "matched_days": 144}
    for x, y in product((0, 1), repeat=2):
        days = [c.simulate(w, 1) for w in c.docket(2, 0, x, y)]
        assert days[:2] == [0, 0]
        assert sorted(days[2:]) == [2, 6]


def test_zero_reserve_and_conditional_fairness():
    # Half the alternating pair fails on day one with no initial reserve.
    a, a2, b, b2 = c.docket(1, 0, 0, 0)
    assert [c.simulate(w, 0) for w in (a, a2, b, b2)] == [1, 0, 1, 3]
    # Two days together identify the exposed pair, unlike single-day snapshots.
    for x, y in product((0, 1), repeat=2):
        a, _, b, _ = c.docket(2, 0, x, y)
        assert a[0] != a[1] and b[0] == b[1]


def test_timing_and_authority_are_distinct():
    for k in range(2, 9):
        for w in c.docket(k, 0, 0, 0)[2:]:
            first = c.simulate(w, k-1)
            assert c.simulate(w, k-1, grant=1, before=first) == 0
            assert c.simulate(w, k-1, grant=1, before=first+1) == first
            assert c.simulate(w, k-1, grant=1, binding=False) == first
            # A process can be prompt yet still underfund the shortfall.
            assert c.simulate(w, k-2, grant=1) == first


def test_sharp_horizon_and_independent_control():
    for m in range(1, 7):
        calendars = [w for w in product((0, 1), repeat=2*m) if sum(w) == m]
        for b in range(m + 1):
            assert any(not c.simulate(w, b) for w in calendars)
            assert any(c.simulate(w, b) and c.simulate(c.complement(w), b)
                       for w in calendars) == (m >= 2*(b+1))
