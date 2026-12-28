from itertools import product
import pytest

from calibration.hermes_desk.causal_agency import practice as a


def test_no_side_signal_at_anchor_and_masked_projection():
    for x, show in product(a.MASKS, (True, False)):
        left = a.pair(x, x, "L", show)
        right = a.pair(x, x, "R", show)
        assert left == right
        assert a.classify(left, right) == "abstain"
        assert (left[0].votes is None) == (not show)
        for i in range(6):
            y = a.toggle(x, i)
            changed = a.pair(x, y, "L", show)
            assert a.pair(x, y, "R", show) == changed[::-1]
            visible = show or a.joint(x) != a.joint(y)
            assert a.classify(left, changed) == ("L" if visible else "abstain")
            assert a.classify(left, changed[::-1]) == ("R" if visible else "abstain")


def test_abstain_counts_and_inconsistent_pairs():
    rows = list(a.demo())
    assert ("decision", "one", 192, 576, 0) in rows
    assert ("ballots", "complement", 128, 0, 0) in rows
    assert all(wrong == 0 for *_, wrong in rows)
    zero, one = (0,)*6, (1,)*6
    before = a.pair(zero, zero, "L", False)
    bad = a.pair(one, one, "R", False)
    with pytest.raises(ValueError):
        a.classify(before, bad)
    with pytest.raises(ValueError):
        a.classify(before, a.pair(zero, one, "L", True))
    with pytest.raises(ValueError):
        a.classify(a.pair(zero, one, "R", False), before)
