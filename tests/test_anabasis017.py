import json
from pathlib import Path

from research.anabasis017 import replay
from research.anabasis017.reader import discover


def room(table, mode):
    return discover(table.__getitem__, lambda d, r: replay.move(table, mode, d, r))


def test_frozen_reader_against_all_rooms():
    raw = Path(replay.__file__).with_name('report.json').read_text()
    assert json.dumps(replay.audit(), sort_keys=True, indent=2) + '\n' == raw


def test_one_surface_never_responds_but_is_essential():
    # X is room light. Y is whether light and action differ.
    table = [0, 3, 0, 3, 1, 2, 1, 2]
    assert all(table[i] // 2 == table[i+4] // 2 for i in range(4))
    result = room(table, 3)
    assert result.decoders == {3: {0: 0, 3: 0, 1: 1, 2: 1}}
    assert result.move == (0, 1)  # Change the light, hold action fixed.
    assert result.carried == (3,)
    assert room(table, 1).carried == ()
    matched = replay.compatible(table, [(i, i+4) for i in range(4)])
    assert matched[1] == matched[3]


def test_passive_confusion():
    self_mark = [0]*4 + [2]*4
    imitation = [0, 0, 2, 2]*2
    assert self_mark[::7] == imitation[::7]
    assert room(self_mark, 2).carried == (2,)
    assert not room(imitation, 3).decoders
    assert room(self_mark, 0).decoders == room(self_mark, 2).decoders
    assert not room(self_mark, 0).carried


def test_duplicate_surfaces_and_negative_witness():
    result = room([0]*4 + [3]*4, 1)
    assert tuple(result.decoders) == (1, 2)
    assert result.carried == (1,)
    empty = room([2]*8, 3)
    assert empty.collision == (0, 7)
    assert empty.move is None


def test_outside_model_repainting_can_mimic_transport():
    # Hidden tracking reads the donor identifier and redraws its old answer.
    # No visible mark survived. The observable transcript is identical.
    table = [0]*4 + [2]*4
    tracker = discover(table.__getitem__, lambda donor, recipient: table[donor])
    assert tracker == room(table, 2)
    assert tracker.carried == (2,)
