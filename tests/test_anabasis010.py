"""Ordered recall, negative controls and loss of recoverable distinctions."""
from itertools import product
import json

import pytest

from research.anabasis010 import bridge, freeze, reference, relay, transfer


def test_calibration():
    result = freeze.freeze()
    assert json.loads(json.dumps(result)) == json.loads((transfer.HERE / "frozen.json").read_text())
    assert [(r["tested"], r["accepted"]) for r in result["counts"]] == [(24336, 0), (97344, 4)]
    for depth in (1, 2):
        assert set(relay.policies(depth)) == set(reference.enumerate_all(depth))


def test_interventions():
    rows = transfer.run()
    assert json.loads(json.dumps(rows)) == json.loads((transfer.HERE / "report.json").read_text())
    for p, row in zip(transfer.frozen(), rows, strict=True):
        for stats in row["scales"].values():
            assert stats == dict(cases=1008, ordered=3024, restored=3024, masked_silent=1008,
                                 unmasked=1008, erased_silent=1008, follows_donor=1008,
                                 keeps_original=0)
        for case in row["limited"]:
            assert case["exact"] <= case["distinct"] <= 64
            if case["witness"]:
                a, b, state = case["witness"]
                assert a != b
                assert relay.expose(p, a, cap=8)[0] == state == relay.expose(p, b, cap=8)[0]
        assert [c["exact"] for c in row["limited"]] == [16, 2, 2, 2, 0, 0]


def test_strict_pulse_limit_and_silence():
    for p in transfer.frozen():
        for n in (0, 32, 33):
            w = (0,)*n
            z = transfer.encode(p, w)
            assert transfer.ask(p, z) == ((w, z) if n <= 32 else None)
        loop = (p[0], ((1, "idle"), (0, "idle")), p[2])
        assert transfer.ask(loop, z) is None
        assert transfer.ask(loop, z, masked=True) == ((), z)


def test_order_even_at_equal_counts_and_same_last_gesture():
    for p in transfer.frozen():
        u, v = (0, 1, 1, 0), (1, 0, 1, 0)
        a, b = transfer.encode(p, u), transfer.encode(p, v)
        assert a != b
        assert transfer.ask(p, a) == (u, a)
        assert transfer.ask(p, b) == (v, b)


def test_local_interpreters_off_winner_paths():
    for move in relay.MOVES:
        for x, y in product(range(1, 9), repeat=2):
            pos = [x, y]
            reference.act(pos, move, 8)
            assert relay.move((x, y), move, 8) == tuple(pos)


def test_corrupt_archive_rejected(monkeypatch, tmp_path):
    monkeypatch.setattr(transfer, "HERE", tmp_path)
    (tmp_path / "frozen.json").write_bytes(b"{}")
    with pytest.raises(ValueError, match="changed calibration"):
        transfer.frozen()


def test_009_reuse():
    rows = bridge.check()
    assert rows == json.loads((transfer.HERE / "bridge.json").read_text())
    assert rows == [{"cases": 1089, "misses": 0}]*4
