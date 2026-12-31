"""Exploratory calibration tests for a stable shared-map probability."""
from fractions import Fraction as F
from math import comb

import pytest
from research.hephaestus010.guard import guarded
from research.hephaestus010.probes import X, fixed_design


def test_duplicate_law():
    for y in X:
        for w in X:
            disagree = sum(a != b for x in X for a in (x, y) for b in (x, w))
            assert disagree == (14 if y == w else 22)
    assert 20*25**13 < 32**13 and 20*25**12 > 32**12
    assert max(F(25, 32)**13, *fixed_design()[2:]) < F(1, 20)


def test_duplicate_guard():
    same = [(1, 1, 2, 2)]*13
    pos, neg = (0, 1, 0, 1, 1), (0, 1, 0, 3, 2)
    assert guarded(same, [pos]*35+[neg]*24) == 'global'
    assert guarded(same, [pos]*34+[neg]*25) == 'partial'
    assert guarded([(1, 1, 2, 1)], None) is None
    for ds, ps in [(same[:-1], []), (same, [pos]*58), (same, [pos]*60),
                   (same*2, []), ([(0, 1, 2, 2)], [])]:
        with pytest.raises(ValueError):
            guarded(ds, ps)


def test_different_sharing_rates():
    # Duplicates always share, distinct trials never do. The guard passes
    # with certainty but votes are fair even on the global device.
    wrong = F(sum(comb(59, i) for i in range(35)), 2**59)
    assert F(9037, 10000) < wrong < F(9038, 10000)
