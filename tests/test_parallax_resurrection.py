import json
from pathlib import Path

import pytest

from research.parallax.resurrection import attacks as a, experiment as e

ROOT = Path(e.__file__).parent


def test_collision():
    x, y = (1, 2, 1, 3), (4, 3, 1, 3)
    assert tuple(e.series(x))[:7] == (0, 0, 0, -2, -5, -11, -23)
    assert tuple(e.series(y))[:7] == (0, 0, 0, -2, -5, -11, -17)
    assert (x[0] < x[1]) != (y[0] < y[1])


def test_complete_round_trip():
    data = e.traces()
    assert len(data) == 1080
    for w, ms in zip(e.WORLDS, data, strict=True):
        assert e.recover(ms[:4]) == w
        assert tuple(e.series(w, offset=101))[3:] == ms
        assert tuple(e.series(w, swap=True))[3:] == tuple(-m for m in ms)
        assert e.recover(ms[1:5]) == (w[0], w[1], w[0]*w[2], w[1]*w[3])
    assert e.summary(data) == json.loads((ROOT/'counts.json').read_text())


def test_historical_and_contour_controls():
    result = a.details()
    assert result == json.loads((ROOT/'controls.json').read_text())
    assert result['physical'] == result['ignore_history'] == 1080
    assert result['reliable_record'] == 2160
    assert result['inverted_record'] == 0


def test_scale_reversal():
    assert e.jump(6, 1, 1) < e.jump(5, 6, 1)
    assert e.jump(6, 1, 2) > e.jump(5, 6, 2)
    assert all(list(e.scores(w))[1:] == [1, 1] for w in e.WORLDS)


def test_outside_model():
    for bad in [(0, 0, 0, 0), (1, 2, 4, 8), (2, 3, 5, 9)]:
        with pytest.raises(ValueError):
            e.recover(bad)
    # A new pole with delayed onset can evade even the held-out panel.
    base = tuple(e.series((1, 2, 1, 3)))
    def altered(k):
        return (base[k] if k < len(base) else 1 - 3*2**(k-3)) + (7**(k-9) if k >= 9 else 0)
    assert tuple(map(altered, range(9))) == base
    assert altered(9) != 1 - 3*2**6
