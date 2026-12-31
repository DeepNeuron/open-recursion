"""Check search coverage, reward ambiguity, nontermination and downstream reuse."""
import json
from itertools import product

import pytest

from research.anabasis009 import bridge, freeze, graphs, link, lookup, transfer, trial


def test_two_enumerations_and_minimum_families():
    archive = transfer.frozen()
    assert json.loads(json.dumps(freeze.search())) == archive
    assert archive["unresolved"] == []
    worlds = archive["solutions"]
    assert worlds["twin"] == worlds["grid"]
    for name, (phase, size, n) in {
        "grid": ("replay", 4, 6), "chain": ("one-pass", 3, 2), "zip": ("one-pass", 3, 4)
    }.items():
        solution = worlds[name]
        assert (solution["phase"], solution["size"], len(solution["graphs"])) == (phase, size, n)
    assert sum(line.startswith("theorem frozen") for line in link.linked()) == 6


def test_same_graphs_even_before_reward_filtering():
    # The one-pass tables are exactly the replay tables without l or r.
    for n in (3, 4):
        left = set(graphs.grow(n, graphs.EXTENDED))
        right = set(graphs.tables(n, graphs.EXTENDED))
        assert left == right
        assert len(left) == (578 if n == 3 else 60460)
        assert {g for g in left if all(r[0] in graphs.BASIC for r in g)} == set(
            graphs.grow(n, graphs.BASIC))


def test_independent_interpreter_and_stream_identity():
    for result in transfer.frozen()["solutions"].values():
        for g in result["graphs"]:
            for x, y in product(range(7), repeat=2):
                marks = trial.execute(g, [object() for _ in range(x)], [object() for _ in range(y)])
                assert len(marks) == transfer.count(g, x, y)
                assert len(trial.execute(g, [None]*x, [None]*y)) == len(marks)


def test_write_only_pulses_and_rewind_loops_do_not_count_as_halts():
    for g in [[["P", 1]], [["R", 2, 0], ["r", 1]], [["L", 1, 1]]]:
        assert trial.execute(g, [0], [0]) is None
        assert transfer.count(g, 1, 1) is None
    assert transfer.count([["P", 0]], 0, 0) == 1


def test_transfer_masks_and_archive():
    result = transfer.score()
    assert json.loads((transfer.HERE / "report.json").read_text()) == result
    cases = transfer.panel()
    assert result["cases"] == len(set(cases)) == 1068
    assert all(max(x, y) > 4 for x, y in cases)
    changed = sum(1 << i for i, p in enumerate(cases) if min(p) > 4)
    assert changed.bit_count() == 786
    for name, rows in result["results"].items():
        expected = changed if name == "twin" else 0
        assert all(int(row["mask_hex"], 16) == expected and
                   row["misses"] == expected.bit_count() for row in rows)


def test_larger_one_pass_table_can_memorize():
    assert lookup.counterexample() == dict(instructions=36, calibration_misses=0, transfer_misses=1012)
    table = [[0, 0, 0], [0, 3, 1], [0, 0, 2]]
    g = lookup.compile_table(table)
    assert all(row[0] in graphs.BASIC for row in g)
    assert all(transfer.count(g, i, j) == table[i][j] for i, j in product(range(3), repeat=2))


def test_refuse_changed_archives(tmp_path, monkeypatch):
    (tmp_path / "seed.json").write_text("{}")
    with pytest.raises(ValueError, match="008 archive"):
        bridge.load(tmp_path, "seed")
    (tmp_path / "frozen.json").write_text("{}")
    monkeypatch.setattr(transfer, "HERE", tmp_path)
    with pytest.raises(ValueError, match="calibration"):
        transfer.frozen()


def test_reuse_summary():
    report = json.loads((transfer.HERE / "reuse.json").read_text())
    assert report == dict(bits=40320, traces=252, results=[dict(starts_correct=True, misses=0)]*6)
