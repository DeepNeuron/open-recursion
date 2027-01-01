"""Temporal identifiability and reversal controls for unordered archives."""

from itertools import permutations
import json
from pathlib import Path

import pytest

from research.anabasis022 import reader, replay

PATH = (0, 1, 3, 23, 21, 13)
BAG = frozenset(PATH)


def test_census():
    report = replay.replay()
    assert json.dumps(report, indent=2, sort_keys=True) + "\n" == (
        Path(replay.__file__).with_name("report.json").read_text()
    )
    assert report["by_archive"]["geometry_gain"] > 0


def test_unique_arrow_with_all_switches_active():
    assert all(len({(x >> bit) & 1 for x in BAG}) == 2 for bit in range(5))
    ans = reader.infer(BAG)
    assert ans.recording == {(PATH, reader.Law(4, 1, 0, "lag"))}
    assert ans.local == ans.symmetric == {PATH, PATH[::-1]}


def test_no_orientation_leak():
    for shuffled in permutations(PATH):
        assert reader.infer(shuffled).directed == {PATH}


def test_relabeling_and_complementing_sensors():
    for perm in permutations(range(5)):
        for mask in (0, 17):
            renamed = tuple(mask ^ sum(((x >> j) & 1) << p for j, p in enumerate(perm))
                            for x in PATH)
            r, s = perm[4], perm[1]
            inv = ((mask >> r) ^ (mask >> s)) & 1
            assert reader.infer(renamed).recording == {(renamed, reader.Law(r, s, inv, "lag"))}


def test_identifiable_distance_without_an_arrow():
    ans = reader.infer({0, 1, 2, 5, 10, 20})
    assert len({reader.separations(p) for p in ans.local}) == 2
    assert len({reader.separations(p) for p in ans.directed}) == 1
    assert len(ans.directed) == 2
    assert {law.source for _, law in ans.recording} == {2, 3}


def test_instantaneous_copy_keeps_both_directions():
    path = (0, 17, 19, 23, 31, 14)  # top switch copies the low switch
    ans = reader.infer(path)
    assert (path, reader.Law(4, 0, 0, "now")) in ans.recording
    assert path[::-1] in ans.directed


def test_time_reversed_preparation_can_fool_the_reader():
    actual = PATH[::-1]
    assert all((x >> 4) == ((y >> 1) & 1) for x, y in zip(actual, actual[1:]))
    ans = reader.infer(actual)
    assert actual not in ans.directed and actual in ans.symmetric
    assert ans.directed == {PATH}


def test_incompatible_and_malformed_sets():
    ans = reader.infer({0, 1, 2, 3, 12, 21})
    assert ans.local and not ans.recording and not ans.symmetric
    assert not reader.infer({0, 7, 11, 13, 14, 31}).local
    for bad in (range(5), range(7), {0, 1, 2, 3, 4, 32}):
        with pytest.raises(ValueError):
            reader.infer(bad)
