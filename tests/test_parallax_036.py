"""Repair replay, feedback isolation and independent finite controls."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product
import json
import shutil

import pytest
import yaml

from calibration.hermes_desk.p036 import benchmark as b, lab, protocol as p

LOG = p.HERE / "calls.jsonl"


def test_registration():
    record = p.HERE.parents[2] / "prereg/PRE-0037.yaml"
    assert yaml.safe_load(record.read_text())["evaluation_data_sha256"] == p.panel_hash()
    assert p.LIMIT == 324
    assert all(lab.failures(n, c) for n, row in enumerate(p.seeds()) for c in row.values())


def test_identical_information_before_filtering():
    seed = p.seeds()[4]["alerts"]
    assert seed == "A12X23"
    count, examples, guarded = (p.job(4, "alerts", a, 1, seed, (1,)) for a in p.ARMS)
    assert count[2] == examples[2] != guarded[2]
    assert examples[1] == guarded[1]
    assert "011 vs 000" not in count[1][-1]["content"]
    assert "011 vs 000" in examples[1][-1]["content"]
    assert lab.witness(4, seed, ()) == 1


@pytest.mark.parametrize("n", range(6))
def test_every_lesson_set(n):
    # Enumerate sufficient subsets without factorizing candidate programs by clause.
    bad = {c: set(lab.failures(n, c)) for c in lab.CODES}
    winners = {c for c, missed in bad.items() if not missed}
    assert len(winners) == 12
    sufficient = []
    for flags in product((False, True), repeat=7):
        m = tuple(i for i, bit in enumerate(flags) if bit)
        live = {c for c, missed in bad.items() if missed.isdisjoint(m)}
        assert live == {a+b for a, b in product(*lab.options(n, m))}
        assert len(live) == lab.remaining(n, m)
        if live == winners:
            sufficient.append(m)
    assert sorted(map(len, sufficient)) == [6, 6, 7]
    assert lab.inventory(n)["certificates"] == [s for s in sufficient if len(s) == 6]


def test_uniform_control_by_failure_classes():
    # Count syntactic multiplicities. Recompute the teacher directly from intersections.
    hist = Counter(frozenset(lab.failures(0, c)) for c in lab.CODES)
    assert len(hist) == 63

    def select(missed, seen):
        return min(missed, key=lambda i: (
            sum(freq for f, freq in hist.items() if f.isdisjoint(seen | {i})), i))

    @lru_cache(None)
    def draw(seen, left):
        live = {f: freq for f, freq in hist.items() if f.isdisjoint(seen)}
        total = Fraction(live[frozenset()])
        if left > 1:
            for f, count in live.items():
                if f:
                    total += count * draw(seen | {select(f, seen)}, left-1)
        return total / sum(live.values())

    for n, row in enumerate(p.seeds()):
        assert Counter(frozenset(lab.failures(n, c)) for c in lab.CODES) == hist
        for seed in row.values():
            i = select(lab.failures(n, seed), frozenset())
            assert b.chance(n, seed) == draw(frozenset([i]), 3)


def test_guarded_progress_and_early_stop():
    books, _ = p.replay()
    for n, row in enumerate(p.seeds()):
        for seat, start in row.items():
            prev, seen = start, ()
            for memory, code in books["guarded"][n][seat]:
                assert set(seen) < set(memory)
                fresh, = set(memory)-set(seen)
                assert fresh in lab.failures(n, prev)
                assert lab.remaining(n, memory) < lab.remaining(n, seen)
                assert not set(memory).intersection(lab.failures(n, code))
                prev, seen = code, memory

    def solve(meta, messages, grammar):
        n = int(meta["id"].split("/")[2])
        return next(c for c in lab.CODES if not lab.failures(n, c))

    solved = p.run(solve)
    assert all(len(h) == 1 for arm in solved.values() for row in arm for h in row.values())


def test_reject_guard_violation():
    def repeat(meta, messages, grammar):
        _, _, i, role = meta["id"].split("/")
        return openings[int(i)][role]

    openings = p.seeds()
    with pytest.raises(ValueError, match="Guard violation"):
        p.run(repeat)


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


@pytest.mark.skipif(not shutil.which("lean"), reason="Requires Lean 4.19.0")
def test_lean():
    from calibration.hermes_desk.p036 import certificate
    certificate.check()


def test_registered_results():
    report = b.score()
    stats = report["stats"]
    assert report["usage"]["calls"] == sum(v["calls"] for v in stats.values()) == 324
    assert report["outcome"] == "supports"
    assert [stats[a]["repaired"] for a in p.ARMS] == [0, 0, 6]
    assert [stats[a]["separated"] for a in p.ARMS] == [62, 62, 220]
    assert stats["examples"]["violations"] == 105
    assert stats["guarded"]["violations"] == 0
    assert stats["guarded"]["alerts"] == 3
    assert stats["guarded"]["first"] == [0, 0, 6]
    assert Fraction(report["expected"]) == Fraction(1373121437, 98415000)
