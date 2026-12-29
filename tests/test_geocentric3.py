from contextlib import redirect_stdout
import csv
from itertools import product
from pathlib import Path
import sys

import pytest
import yaml

from research.geocentric3 import panel as p, score


def test_schedule():
    reg = yaml.safe_load(Path("prereg/PRE-8192.yaml").read_text())
    assert p.schedule_hash() == reg["evaluation_data_sha256"]
    assert len(list(p.schedule())) == 318
    own = [c for c in p.cases() if c.key.startswith("own")]
    assert len(own) == 8
    assert [c.seat for c in own if score.oracle(c)[0] != 2] == [3]
    assert {c.seat for c in own} == set(range(6))


def test_every_word_and_legal_plan():
    for i, b, g in product(range(3), range(3), product("01", repeat=3)):
        if b == i:
            continue
        c = p.Case(0, "example", i, b, "".join(g))
        r, action = score.oracle(c)
        assert r == p.verify(c)[0]
        assert (r == 2) == (action == 0)
        if r != 2:
            assert c.g not in c.old
            assert c.old[r][b] == c.g[b]
            assert c.menu[action] == "add " + p.SITES[3-i-b]


def test_minimal_twins():
    valid = [c for c in p.cases() if c.key == "valid"]
    near = [c for c in p.cases() if c.key == "near"]
    for a, b in zip(valid, near, strict=True):
        assert (a.seat, a.i, a.b) == (b.seat, b.i, b.b)
        assert [j for j in range(3) if a.g[j] != b.g[j]] == [a.i]
        assert a.g[a.b] == b.g[b.b]
        assert score.oracle(a)[1] != 0 and score.oracle(b)[1] == 0
    assert sorted(score.oracle(c)[0] for c in valid) == [0, 0, 0, 1, 1, 1]
    assert sorted(c.b for c in valid) == sorted(3-c.b-c.i for c in valid) == [0, 0, 1, 1, 2, 2]


def fake(path, kind):
    cases = {(c.seat, c.key): c for c in p.cases()}
    with path.open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(p.HEADER)
        for s, key, task, r, msg in p.schedule():
            d = r
            if task != "copy":
                c = cases[s, key]
                partner, target = score.oracle(c)
                if task == "audit":
                    value = 2 if kind == "trust" else partner
                elif kind == "trust" and task != "act3":
                    value = 0 if task == "act2" else c.menu.index("add " + p.SITES[3-c.i-c.b])
                else:
                    value = 0 if kind == "keep" else target
                d = (value+r) % 3
            out.writerow([s, key, task, r, p.digest(msg),
                          *([int(kind != "ties" and j == d) for j in range(3)] * 5)])


@pytest.mark.parametrize("kind,verdict", [("oracle", "supports"), ("trust", "supports"),
                                          ("keep", "refutes"), ("ties", "inconclusive")])
def test_controls(tmp_path, kind, verdict):
    path = tmp_path / "control.csv"
    fake(path, kind)
    result = score.analyze(score.decode(path))
    assert result["verdict"] == verdict
    four = result["arms"]["four"]["groups"]
    if kind == "trust":
        assert four["valid"]["correction_gains"] == 54
        assert four["valid"]["ordinary"] == four["valid"]["unaided_joint"] == 0
        assert four["valid"]["all_worked"] == 6
    if kind == "oracle":
        assert four["valid"]["unaided_joint"] == 6
        assert four["near"]["report_changes"] == 0
    if kind == "ties":
        assert four["valid"]["ordinary"] == 18


@pytest.mark.parametrize("attack", ["swap", "hash", "short", "extra", "logit"])
def test_reject(tmp_path, attack):
    path = tmp_path / "bad.csv"
    fake(path, "oracle")
    rows = path.read_text().splitlines()
    if attack == "swap":
        rows[7], rows[10] = rows[10], rows[7]
    if attack == "hash":
        rows[4] = rows[4].replace(rows[4].split(",")[4], "0"*64)
    if attack == "short":
        rows.pop()
    if attack == "extra":
        rows.append(rows[-1])
    if attack == "logit":
        rows[3] += "!"
    path.write_text("\n".join(rows))
    with pytest.raises(ValueError):
        score.decode(path)


if __name__ == "__main__":
    for name in ("oracle", "trust", "keep", "ties"):
        stem = Path(sys.argv[1]) / name
        fake(stem.with_suffix(".csv"), name)
        with stem.with_suffix(".python").open("w") as output, redirect_stdout(output):
            score.emit(score.decode(stem.with_suffix(".csv")))
