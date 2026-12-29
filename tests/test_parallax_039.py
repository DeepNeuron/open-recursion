"""Independent instrument checks, information bounds and transcript failures."""
from hashlib import sha256
from itertools import combinations, permutations
import json

import pytest
import yaml

from calibration.hermes_desk.p039 import benchmark as b, protocol as p


def test_registration():
    record = p.HERE.parents[2] / "prereg/PRE-0040.yaml"
    assert yaml.safe_load(record.read_text())["evaluation_data_sha256"] == sha256(
        (p.HERE / "protocol.py").read_bytes()).hexdigest()
    assert len(set(p.schedule())) == 36


@pytest.mark.parametrize("bank", range(3))
def test_static_vs_active(bank):
    assert sorted(p.BANKS[bank][2]) == list("012345678")
    # Derive the partitions directly from the printed ABC signatures,
    # without reading the hidden target or its polarity mask.
    def seen(key, d):
        v, j = p.experiment(bank, d)
        return int(p.reference(bank, 0, v)[key.index(p.NEW[j])])

    for key in p.KEYS:
        assert all(seen(key, d) == p.read(bank, key, d) for d in p.DIGITS)
        for answer in p.KEYS:
            assert (b.transfer(bank, key, answer) == 18) == (key == answer)

    def identified(ds):
        codes = [tuple(seen(k, d) for d in ds) for k in p.KEYS]
        return sum(codes.count(c) == 1 for c in codes)

    assert max(map(identified, combinations(p.DIGITS, 4))) == 6
    assert sum(map(identified, permutations(p.DIGITS, 3))) == (312, 312, 234)[bank]*6
    expected = (dict(histogram={4: 78, 0: 6}, best=4, uniform="26/7") if bank < 2
                else dict(histogram={4: 54, 3: 6, 0: 24}, best=4, uniform="39/14"))
    assert b.fixed(bank) == expected
    nodes = b.control(bank)
    paths = [b.follow(bank, k, nodes) for k in p.KEYS]
    assert sorted(row["tests"] for row in paths) == [2, 2, 3, 3, 3, 3]
    assert all(row["unique"] and row["full"] for row in paths)


def test_ledger_only_changes_decision_context():
    for bank in range(3):
        nodes = b.control(bank)
        for history in nodes:
            raw, ledger = [p.job("alerts", bank, arm, history) for arm in p.ARMS]
            assert raw[2:] == ledger[2:]
            if len(p.consistent(bank, history)) == 1:
                assert raw[1] == ledger[1] and raw[3] == p.KEYS
            else:
                assert "Remaining mappings" not in raw[1][1]["content"]
                assert "Remaining mappings" in ledger[1][1]["content"]
                assert len(raw[3]) == 9-len(history)


def test_shared_prefix_and_stopping():
    trees, _ = b.replay(p.HERE / "calls.jsonl")
    assert len(trees) == 36
    for (_, i, _), tree in trees.items():
        reached = set()
        for key in p.KEYS:
            row = b.follow(i, key, tree)
            h = row["history"]
            assert len(h) == len(dict(h)) <= 3
            assert len(h) == 3 or row["unique"]
            for t in range(len(h)):
                assert len(p.consistent(i, h[:t])) > 1
                assert tree[h[:t]] == h[t][0]
            reached.update(h[:t] for t in range(len(h)+1))
        assert reached == set(tree)


@pytest.mark.parametrize("field", [0, 1, 2, 3, 4, 5, 6, "short", "duplicate", "order"])
def test_reject_corruption(tmp_path, field):
    rows = (p.HERE / "calls.jsonl").read_text().splitlines()
    if field == "short":
        rows.pop()
    elif field == "duplicate":
        rows.append(rows[-1])
    elif field == "order":
        rows[0], rows[1] = rows[1], rows[0]
    else:
        first = json.loads(rows[0])
        first[field] = "invalid"
        rows[0] = json.dumps(first)
    log = tmp_path / "bad.jsonl"
    log.write_text("\n".join(rows))
    with pytest.raises(ValueError):
        b.replay(log)


def test_registered_totals_and_adaptive_witness():
    out = b.score()
    assert out["outcome"] == "supports"
    assert out["best"] == 72 and out["uniform"] == "429/7"
    assert out["usage"]["calls"] == 357
    for arm, row in zip(p.ARMS, [(72, 13, 85, 32, 294, 0), (74, 16, 88, 30, 295, 1)], strict=True):
        stats = out["stats"][arm]
        assert tuple(stats[k] for k in ("unique", "supported", "contradicted",
                                       "idle", "tests", "complete")) == row
        assert stats["exact"] == stats["full"] == 18 and stats["held"] == 1176
    for i in range(3):
        for role in p.SEATS:
            assert len({r["guess"] for arm in p.ARMS for r in out["traces"][arm][i][role]}) == 1
    old, new = (out["traces"][a][2]["tape"] for a in p.ARMS)
    assert [r["key"] for r in old if not r["unique"]] == ["DFE", "FDE"]
    assert all(r["unique"] for r in new)
    assert {r["history"][-1][0] for r in new} == {"5", "8"}
