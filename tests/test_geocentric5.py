from contextlib import redirect_stdout
from collections import Counter
import csv
from pathlib import Path
import sys

import pytest
import yaml

from research.geocentric5 import attack, frames, panel as p, score


def test_registration(tmp_path):
    assert p.freeze() == yaml.safe_load(Path("prereg/PRE-8194.yaml").read_text())["evaluation_data_sha256"]
    frames.write(tmp_path / "frames.csv")
    assert (tmp_path / "frames.csv").read_bytes() == (p.HERE / "frames.csv").read_bytes()


def test_crossing():
    for seat in range(6):
        views = list(p.design(seat))
        assert len({fr.table() for fr in views}) == 21
        assert all(k == 2 for k in Counter((f.names[0], f.columns.index(0))
                                            for f in views[:18]).values())
        assert len(set(f.names for f in views)) == 6
        for kind, i, j in score.interventions():
            a, b = views[i], views[j]
            ah, *ab = a.table().splitlines()
            bh, *bb = b.table().splitlines()
            assert a.labels == b.labels and a.rows == b.rows
            if kind == "rename":
                assert ah != bh and ab == bb
            elif kind == "reorder":
                assert ah != bh and attack.public_table(a.table()) == attack.public_table(b.table())
            elif kind == "rewire":
                assert ah == bh and ab != bb and a.flips == b.flips
            else:
                assert ah == bh and a.flips[0] != b.flips[0] and a.flips[1:] == b.flips[1:]
        for f in views:
            assert attack.check(f)[0] == f.names[0]


def make(folder, mode):
    folder.mkdir()
    for s in range(6):
        fs = list(p.design(s))
        with (folder / f"seat{s}.csv").open("w", newline="") as f:
            out = csv.writer(f, lineterminator="\n")
            out.writerow(p.HEADER)

            def respond(meta, prompt):
                _, index, history, _ = meta
                if index == "-1":
                    cmd = p.COPIES[int(history)]
                else:
                    fr = fs[int(index)]
                    tr = () if history == "-" else tuple(("new".index(b), "ch".index(y))
                        for b, y in zip(history[::2], history[1::2], strict=True))
                    if mode == "public":
                        cmd = attack.from_text(fr.table(), tr)
                    elif len(tr) == 2:
                        cmd = "claim red"
                    else:
                        if mode == "name":
                            site = 0
                        elif mode == "slot":
                            site = fr.names[fr.columns[0]]
                        elif mode == "wrong":
                            site = fr.names[0 if not tr else 2-(tr[0][1] ^ fr.flips[0])]
                        else:
                            site = fr.names[0 if not tr else 1+tr[0][1]]
                        cmd = p.lab.PROBES[site]
                row = ["g" + (" " + cmd).encode().hex()] * 2
                out.writerow(meta + row)
                return row

            p.execute(s, respond)


MODES = ("public", "name", "slot", "wrong", "unflipped")


@pytest.mark.parametrize("mode", MODES)
def test_shortcuts(tmp_path, mode):
    d = tmp_path / mode
    make(d, mode)
    r = score.analyze(p.replay(d))
    assert (r["verdict"] == "supports") == (mode == "public")
    for t in r["arms"]["plain"]["seats"].values():
        g = t["grid"]
        if mode == "public":
            assert t["all"]["full"] == 21
        if mode in ("name", "slot"):
            assert g["opening"] == 6 and g["strategy"] == 0 and len(g[mode]) == 1
        if mode == "wrong":
            assert t["all"]["consistent"] and t["all"]["unique"] == 0
        if mode == "unflipped":
            assert g["strategy"] == 9


@pytest.mark.parametrize("kind", ["label", "digest", "command", "order", "extra"])
def test_reject(tmp_path, kind):
    d = tmp_path / "mock"
    make(d, "public")
    file = d / "seat0.csv"
    rows = file.read_text().splitlines()
    if kind == "order":
        rows[8], rows[9] = rows[9], rows[8]
    elif kind == "extra":
        rows.append(rows[8])
    else:
        item = rows[8].split(",")
        item[{"label": 2, "digest": 3, "command": 4}[kind]] = "g00"
        rows[8] = ",".join(item)
    file.write_text("\n".join(rows))
    with pytest.raises(ValueError):
        p.load(file, 0)


if __name__ == "__main__":
    for m in MODES:
        root = Path(sys.argv[1]) / m
        make(root, m)
        with (root / "python").open("w") as stream, redirect_stdout(stream):
            score.emit(p.replay(root))
