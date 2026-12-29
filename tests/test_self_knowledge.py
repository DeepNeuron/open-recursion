from itertools import product

from research.parallax.self_knowledge import desk as d


def test_signatures_and_status():
    assert [d.signature(s) for s in d.STATES] == [0, 0, 0, 3, 4, 4, 4, 0]
    assert d.evaluate(()) == (4, 2, 1)
    assert len(d.SENSORS) == 35
    assert d.shape(30) == d.shape(114) == ((1, 2), (2, 3))
    assert d.evaluate((30,)) == (4, 2, 1)
    assert d.evaluate((114,)) == (2, 1, 0)
    assert d.evaluate((30, 114)) == (0, 0, 0)


def test_census_including_negative_results():
    report = d.census()
    assert report["witness"] == (30, 114)
    assert report["pairs"] == 925
    assert report["counts"] == {"partner": 84, "self": 84, "tie": 425, "mixed": 332}
    assert report["signed"] == [0, 0, 0]
    assert report["exact"]["partner"] == 54
    assert d.census(matched=False)["pairs"] == 1225


def test_swap_complement_and_ignoring_duplicate_channels():
    for u, v in product(d.SENSORS, repeat=2):
        a, b = d.evaluate((u,)), d.evaluate((v,))
        assert d.evaluate((u, u)) == d.evaluate((255-u,)) == a
        assert d.evaluate((u, v)) == d.evaluate((v, u))
        assert d.evaluate((u, v)) == d.evaluate((255-u, 255-v))
        assert all(z <= min(x, y) for x, y, z in zip(a, b, d.evaluate((u, v)), strict=True))
        assert d.classify(b, a) == dict(self="partner", partner="self", tie="tie",
                                        mixed="mixed")[d.classify(a, b)]


def test_no_single_balanced_sensor_is_exact():
    for m in d.SENSORS:
        assert d.evaluate((m,))[1] > 0
    # For a running desk, 011 and 111 collapse for the partner.
    assert d.bit(114, 3) == d.bit(114, 7)
    assert d.bit(30, 3) != d.bit(30, 7)
    assert d.signature(3) != d.signature(7)
