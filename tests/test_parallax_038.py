"""Check the anonymous task independently with the closed-form gate swap."""
from hashlib import sha256
from itertools import combinations, product
import json

import pytest
import yaml

from calibration.hermes_desk.p038 import benchmark as b, protocol as p


def test_frozen_protocol():
    plan = yaml.safe_load((p.HERE.parents[2] / "prereg/PRE-0039.yaml").read_text())
    assert sha256((p.HERE / "protocol.py").read_bytes()).hexdigest() == plan["evaluation_data_sha256"]
    assert len(set(p.schedule())) == 216
    assert len(p.MAPS) == 6 and len(p.TASKS) == 12
    assert set(p.PROBES).isdisjoint(p.HELD)
    assert sorted(p.PROBES + p.HELD) == list(combinations(range(4), 2))


def test_no_hidden_identifiers():
    for n, size in enumerate((1, 3, 6)):
        for seat in p.SEATS:
            prompts = [p.job(seat, i, n) for i in range(12)]
            assert len({meta["input"] for meta, _ in prompts}) == size
            for label in p.MAPS:
                opposite = label[1]+label[0]+label[2]
                assert prompts[p.MAPS.index(label)][1] == prompts[6+p.MAPS.index(opposite)][1]


def test_probe_minimum_and_transfer():
    for i, (flip, key) in enumerate(p.TASKS):
        expected = key[1]+key[0]+key[2] if flip else key
        assert p.survivors((flip, key), 2) == [expected]
        assert [c for c in p.MAPS if b.correct(i, c)] == [expected]
        assert b.held(i, expected) == 12
        for pair in combinations(range(4), 2):
            assert sum(p.fits(c, p.table((flip, key), [pair])) for c in p.MAPS) >= 2
    assert all(sum(b.correct(i, c) for i in range(12)) == 2 for c in p.MAPS)


def test_registered_counts():
    result = b.score()
    assert result["outcome"] == "refutes"
    assert [s["violations"] for s in result["arms"]] == [0, 48, 60]
    assert [s["expected_uniform_consistent"] for s in result["arms"]] == [12, 36, 72]
    for s in result["arms"]:
        assert s["correct"] == 12 and s["paired"] == 0 and s["held"] == 576
        assert s["plurality"] == 2 and s["by_polarity"] == [6, 6]
        assert set(s["by_role"].values()) == {2}
    book, _ = b.replay(p.HERE / "calls.jsonl")
    for seat in p.SEATS:
        assert len({book[seat,i,n] for i,n in product(range(12),range(3))}) == 1
    assert b.vote(["MLK", "KLM", "KLM", "MLK", "KML", "LMK"]) == "MLK"


@pytest.mark.parametrize("field", ["answer", "id", "model", "input", "ms", "drop", "extend"])
def test_fail_closed(tmp_path, field):
    rows = (p.HERE / "calls.jsonl").read_text().splitlines()
    if field == "drop":
        rows.pop()
    elif field == "extend":
        rows.append(rows[-1])
    else:
        rows[0] = json.dumps({**json.loads(rows[0]), field: "invalid"})
    path = tmp_path / "bad.jsonl"
    path.write_text("\n".join(rows))
    with pytest.raises(ValueError):
        b.replay(path)
