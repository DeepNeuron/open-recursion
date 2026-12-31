import json
from itertools import product

from research.anabasis016 import anchors, replay


def test_direct_decoder_and_all_minima():
    report = replay.audit()
    assert json.dumps(report, sort_keys=True, indent=2) + '\n' == (replay.HERE/'report.json').read_text()
    regimes = [report['regimes'][name] for name in replay.REGIMES]
    assert [r['seven']['size'] for r in regimes] == [1, 1, 3, 7, 7, 7]
    assert regimes[2]['seven']['ties'] == [11]
    assert [r['prior'] for r in regimes] == [269, 166, 15, 0, 0, 0]
    assert all(r['plans'] == 3**7 - 1 for r in regimes)


def test_frozen_geometry():
    plans = replay.frozen()
    for d in range(1, 128):
        assert [replay.pack(pair) for pair in replay.graph(replay.bits(d))] == anchors.links(d)
        assert plans[d - 1] == anchors.plan(d)
    assert anchors.weakest(127, 0) == (0, 127)
    assert anchors.weakest(127, 1) == (2, 2)
    assert anchors.weakest(127, 11) == (3, 4)
    assert anchors.weakest(127, 127) is None


def test_one_visible_gap_vs_one_silent_error():
    sites = replay.bits(127)
    edges = replay.graph(sites)
    # One of the two traces touching B says "different". Either can be wrong.
    left = {i: 0 for i in sites}
    right = {**left, 2: 1}
    sample = tuple(int(e == (2, 3)) for e in edges)
    candidates = list(replay.decode('wrong', sites, {1: 0}, sample))
    assert left in candidates and right in candidates
    assert list(replay.decode('wrong', sites, {1: 0, 2: 0, 4: 0}, sample)) == [left]
    gap = tuple(None if e == (2, 3) else 0 for e in edges)
    assert list(replay.decode('missing', sites, {1: 0}, gap)) == [left]


def test_drift_and_control():
    sites = replay.bits(127)
    fixed = {1: 0, 2: 0, 4: 0}
    identical = (0,) * 9
    assert len(list(replay.decode('intact', sites, fixed, identical))) == 1
    assert len(list(replay.decode('fresh', sites, fixed, identical))) == 5
    assert len(list(replay.decode('absent', sites, fixed, ()))) == 16


def test_no_history_in_the_choice_and_unique_inverse():
    sites = replay.bits(127)
    edges = replay.graph(sites)
    keep = replay.bits(anchors.plan(127)['keep'][2])
    for values in product((0, 1), repeat=7):
        past = dict(zip(sites, values, strict=True))
        given = {i: past[i] for i in keep}
        assert list(replay.decode('wrong', sites, given, replay.readings(edges, past))) == [past]


def test_swap_in_proposal_191():
    sites = replay.bits(127)
    edges = replay.graph(sites)
    original = {i: int(bool(i & 4)) for i in sites}
    old = dict(replay.prior.keep(tuple(original.items())))
    assert old == {1: 0, 3: 0, 4: 1}
    sample = replay.replace(replay.readings(edges, original), edges.index((2, 6)), 0)
    candidates = list(replay.decode('wrong', sites, old, sample))
    assert original in candidates and {**original, 2: 1} in candidates
    new = {1: 0, 2: 0, 4: 1}
    assert list(replay.decode('wrong', sites, new, sample)) == [original]
