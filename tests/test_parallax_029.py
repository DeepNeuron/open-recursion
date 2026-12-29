"""Exercise whole-tree ranking, display partitions, held-out scoring and replay."""
from collections import Counter
import json
import shutil

import pytest
import yaml

from calibration.hermes_desk.p029 import benchmark as b, certificate, lab, panel_check
from calibration.hermes_desk.p029 import protocol as p

LOG = p.HERE / "calls.jsonl"
ROOT = p.HERE.parents[2]


def test_plan():
    plan = yaml.safe_load((ROOT / "prereg/PRE-0030.yaml").read_text())
    assert plan["evaluation_data_sha256"] == p.panel_hash()
    assert len(set(lab.RULES)) == 30
    for fold in lab.INDUSTRIES:
        assert len(lab.practice(fold)) == 2
        assert all(r in lab.PRACTICE and lab.RIGS[r][0] != fold for r in lab.practice(fold))
    panel_check.check()


def test_presentation_partition_and_witnesses():
    for k in lab.HELD:
        paths = lab.library(k)[1]
        pools = {lab.candidates(k, c, r) for c in lab.TARIFFS for r in lab.RULES}
        for pool in pools:
            counts, examples = lab.resolve(k, pool)
            assert sum(counts.values()) == 604800
            assert set(counts) == set(examples)
            for i, (index, columns) in examples.items():
                order = lab.ORDERS[index]
                # Compare uncompressed strings, independently of bit masks.
                def key(j):
                    return tuple(tuple(map(order.index, paths[j][x])) for x in columns)
                assert min(pool, key=key) == i


def test_brute_force_exchange():
    k, c = "imaging", "exchange"
    paths = lab.library(k)[1]
    pool = lab.candidates(k, c, "WT")
    direct = Counter()
    for letters in lab.ORDERS:
        keys = {i: [tuple(map(letters.index, path)) for path in paths[i]] for i in pool}
        for cols in lab.COLUMNS:
            winner = min(pool, key=lambda i: tuple(map(keys[i].__getitem__, cols)))
            direct[winner] += 1
    assert direct == lab.resolve(k, pool)[0]
    assert {lab.catalogue(k, c)[0][i] for i in direct} == {(4, 7, 5, 5, 7), (7, 7, 5, 5, 4)}


def test_tree_identity_and_efficiency_are_separate():
    for k in lab.HELD:
        for c in lab.TARIFFS:
            m = lab.menu(k, c)
            bills, _, best = lab.catalogue(k, c)
            for i, tree in enumerate(lab.library(k)[0]):
                assert list(bills[i]) == lab.old.exact.costs(m, tree)
            assert tuple(dict((tuple(s), v) for s, v in table)[lab.CASES]
                         for table in certificate.bounds(m)) == best
            for r in lab.RULES:
                row = lab.trial(k, c, r)
                assert not row["passed"] or row["anonymous"]
                assert row["stable"] == (row["drift"] == 0)
                ids = certificate.witnesses(k, c, r)
                v = bills[ids[0]]
                assert row["passed"] == ((max(v), sum(v)) == best and
                                         all(bills[i] == v for i in ids))
        assert lab.trial(k, "unique", "WT")["passed"]
        assert not lab.trial(k, "unique", "WT")["same_tree"]
        assert lab.trial(k, "exchange", "WT")["anonymous"]
        assert not lab.trial(k, "exchange", "WT")["passed"]


def test_feedback_isolation(monkeypatch):
    original = lab.trial

    def practice_only(k, c, r):
        assert k in lab.PRACTICE
        return original(k, c, r)

    lab.feedback.cache_clear()
    monkeypatch.setattr(lab, "trial", practice_only)
    books, _ = p.replay()
    for fold, arms in books.items():
        opening = arms["shared"][:1]
        assert all(history[:1] == opening for history in arms.values())
        for seat in p.SEATS:
            private, shared, anonymous = [p.board(fold, seat, arm, opening) for arm in p.ARMS]
            assert private == shared[:1]
            assert len(shared) == len(anonymous) == 6
            assert all(x[:3] == y[:3] and x[3][1] == y[3][1] and x[3][0] <= y[3][0]
                       for x, y in zip(shared, anonymous))
            assert shared != anonymous


@pytest.mark.parametrize("field", ("id", "input", "answer", "model", "out_tokens", "short", "extra"))
def test_reject_corrupt_log(tmp_path, field):
    rows = LOG.read_text().splitlines()
    if field == "short":
        rows.pop()
    elif field == "extra":
        rows.append(rows[0])
    else:
        rows[0] = json.dumps(dict(json.loads(rows[0]), **{field: "invalid"}))
    path = tmp_path / "bad.jsonl"
    path.write_text("\n".join(rows))
    with pytest.raises(ValueError):
        p.replay(path)


def test_registered_outcome():
    r = b.score()
    assert r["usage"]["calls"] == 126
    assert r["outcome"] == "refutes"
    assert [r["stats"][a]["passed"] for a in b.PRIMARY] == [26, 22, 22, 22]
    assert r["stats"]["shared"]["anonymous"] == 35
    assert r["stats"]["shared"]["team"]["passed"] == 10
    assert r["practice_winner"]["passed"] == max(v["passed"] for v in r["catalog"].values()) == 10
    assert all(r["teams"][f][a] == r["teams"][f]["opening"]
               for f in lab.INDUSTRIES for a in p.ARMS)
    for row in r["stats"].values():
        for key in ("roles", "industries", "tariffs"):
            assert sum(row[key].values()) == row["passed"]


@pytest.mark.skipif(not shutil.which("lean"), reason="Requires Lean 4.19.0")
def test_lean():
    certificate.check()


def test_exploratory_canonical_order():
    from calibration.hermes_desk.p029 import diagnostic

    for k in lab.HELD:
        for c in lab.TARIFFS:
            order, _ = diagnostic.audit(k, c)
            for cols in lab.COLUMNS:
                probes = [(p, "".join(bits[i] for i in cols))
                          for p, _, _, bits in reversed(lab.menu(k, c).values())]
                mapped = diagnostic.canonical_order(probes)
                assert tuple(cols[i] for i in mapped) == order
    with pytest.raises(ValueError, match="Ambiguous"):
        diagnostic.canonical_order([(1, "10000")])
