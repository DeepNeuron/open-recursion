"""Independent set-partition and Boolean-function checks for constitutional evidence."""
from itertools import combinations, product
import json
import shutil

import pytest
import yaml

from calibration.hermes_desk.p034 import benchmark as b, lab, panel, protocol as p

LOG = p.HERE / "calls.jsonl"


def test_plan():
    record = p.HERE.parents[2] / "prereg/PRE-0035.yaml"
    assert yaml.safe_load(record.read_text())["evaluation_data_sha256"] == p.panel_hash()
    assert len(lab.VALID) == 729
    assert len(set(x.links for x in panel.LAYOUTS)) == 6
    assert len(set(panel.PRACTICE)) == 8
    assert len(set(panel.WORLDS) - set(panel.PRACTICE)) == 7
    assert set(b.BLIND) <= set(panel.PRACTICE)


def test_all_assignments_and_decoder():
    canonical = set()
    for w in product(range(4), repeat=4):
        ids = list(dict.fromkeys(w))
        code = "".join(str(ids.index(x)) for x in w)
        canonical.add(code)
        assert panel.label(code) == ("Y" if len(ids) >= 3 else "X")
        adjacent = sum(x == y for x, y in zip(w, w[1:]))
        bit = (w[0] == w[2] and w[1] == w[3]) if not adjacent else w[0] == w[3]
        assert bit == lab.emit(panel.LAYOUTS[0], "A13A22", code)
        assert (adjacent < 2 and not bit) == (len(ids) >= 3)
    assert canonical == set(panel.WORLDS)
    assert len(canonical) == 15


def test_no_context_free_bit_and_two_suffice():
    pairs = lab.conflicts(panel.WORLDS)
    assert len(pairs) == 7

    def signals(w):
        return int(panel.bits(w, panel.LINKS), 2)

    for table in product((0, 1), repeat=8):
        assert any(table[signals(a)] == table[signals(b)] for a, b in pairs)

    def two(w):
        a, b, c = panel.bits(w, panel.LINKS)
        return b, a == c == "1"

    assert all(two(a) != two(b) for a, b in pairs)
    for raw in combinations(panel.LINKS, 2):
        assert any(panel.bits(a, raw) == panel.bits(b, raw) for a, b in pairs)


def test_unseen_counterexample():
    m = panel.LAYOUTS[0]
    assert lab.feedback(m, "A13X12") == (0, 0)
    assert lab.missed(m, "A13X12", panel.WORLDS) == (("0100", "0122"),)
    assert b.measure(m, "A13A22")["universal"]
    assert b.measure(m, "X11X11")["resolved"] == 4
    assert b.measure(m, "A11A11")["blind"] is False
    with pytest.raises(ValueError):
        lab.emit(m, "A00A00", "0123")


@pytest.mark.parametrize("layout", panel.LAYOUTS)
def test_exhaustive(layout):
    # Rebuild the public and disclosed groups without the collision judge.
    gates = {"A": all, "O": any, "X": lambda x: sum(x) == 1}
    winners = []
    for program in lab.PROGRAMS:
        groups = {}
        for w in panel.WORLDS:
            old = tuple(a == b for a, b in zip(w, w[1:]))
            op, i, j = program[3:] if any(old) else program[:3]
            links = [layout.links[int(x)-1] for x in (i, j)]
            response = gates[op]([w[int(x)-1] == w[int(y)-1] for x, y in links])
            groups.setdefault((old, response), set()).add(len(set(w)) >= 3)
        perfect = all(len(g) == 1 for g in groups.values())
        assert perfect == (not lab.missed(layout, program, panel.WORLDS))
        if perfect:
            winners.append(program)
    assert len(winners) == 12
    assert all(x[:3] != x[3:] for x in winners)


def test_arms_and_practice_boundary(monkeypatch):
    true_missed = lab.missed

    def guard(layout, code, worlds):
        assert worlds == panel.PRACTICE
        return true_missed(layout, code, worlds)

    monkeypatch.setattr(lab, "missed", guard)
    books, _ = p.replay()
    for i, m in enumerate(panel.LAYOUTS):
        row = books["opening"][i]
        new = dict(row, charts="A13A22" if row["charts"] != "A13A22" else "X11X11")
        for stage in p.STAGES:
            a, c = [p.job(m, "quotes", stage, d) for d in (row, new)]
            assert (a == c) == (stage in ("opening", "private"))
            assert a[2] == c[2]
            assert ("missed pairs" in a[1][1]["content"]) == (stage in ("private", "shared"))
        assert lab.combine(m, list(row.values())) in lab.VALID
    assert lab.combine(panel.LAYOUTS[0], ["A13X11", "X11A22"]) == "A13A22"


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
    from calibration.hermes_desk.p034 import certificate
    certificate.check()


def test_registered_result():
    report = b.score()
    assert report["usage"]["calls"] == 144
    ref = report["baseline"]
    assert (ref["fixed"], ref["practice"], ref["blind"], ref["fixed_best"]) == (0, 16, 256, 12)
    for row in report["stats"].values():
        assert sum(row["layouts"]) == sum(row["roles"].values()) == row["universal"]
        assert row["universal"] <= row["practice"] <= row["blind"] <= 36
        assert row["separated"] <= 252 and row["resolved"] <= 540
    assert report["outcome"] == "refutes"
    assert [report["stats"][a]["separated"] for a in p.STAGES] == [62, 59, 58, 59]
    for a in p.STAGES:
        row = report["stats"][a]
        assert row["universal"] == row["team"] == 0 and row["practice"] == 1
        assert report["books"][a][4]["alerts"] == "A12X23"
