"""SOVEREIGN IV compatibility controls. Masks indicate portable recipients."""
import json
from itertools import combinations
from pathlib import Path

from research.parallax.compatible_exits import assignments as a


def test_registered_replay():
    counts = a.replay()
    assert counts == json.loads(Path(a.__file__).with_name("counts.json").read_text())
    assert counts["families"] == sum(2 ** (n*(n-1)//2) for n in range(2, 6))


def test_star_and_wrong_person():
    losses = [a.world(4, (0, i)) for i in range(1, 4)]
    assert all(case[1] for case in losses)
    assert not all(case[2] for case in losses)
    assert all(case[14] for case in losses)


def test_complete_and_one_at_a_time():
    for n in range(2, 6):
        losses = [a.world(n, pair) for pair in combinations(range(n), 2)]
        assert all(a.least(row) == 1 for row in losses)
        for i in range(n):
            # Leave only recipient i dependent.
            assert all(row[((1 << n) - 1) ^ (1 << i)] for row in losses)
        assert a.least(list(map(all, zip(*losses, strict=True)))) == n-1


def test_pairwise_checks_miss_three_way_contention():
    # Outside the theorem. Four seats exist. Three people share two of them.
    options = [{0, 1}, {0, 1}, {0, 1}, {2, 3}]
    assert not a.assignable(options, 0)
    for i, j in combinations(range(4), 2):
        assert a.assignable(options, 15 ^ (1 << i) ^ (1 << j))
    assert a.assignable(options, 1)
    assert not a.assignable(options, 8)


def test_recipient_specific_and_pooled_copies():
    # One conversion deployable after the outage suffices for every pair.
    # Choosing that person's identity before the outage generally fails.
    cases = [a.world(3, pair) for pair in combinations(range(3), 2)]
    masks = [1, 2, 4]
    assert all(any(row[m] for m in masks) for row in cases)
    assert not any(all(row[m] for row in cases) for m in masks)
