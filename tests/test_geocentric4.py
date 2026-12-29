from contextlib import redirect_stdout
import csv
from itertools import product
from pathlib import Path
import sys

import pytest
import yaml

from research.geocentric4 import attack, lab, panel as p, score


def test_registration():
    reg = yaml.safe_load(Path("prereg/PRE-8193.yaml").read_text())
    assert p.freeze() == reg["evaluation_data_sha256"]


def test_all_trees():
    attack.cross_check()
    for row in attack.census():
        assert row["record_count_histogram"] == {"2": 10, "3": 16, "4": 1}
        assert row["fixed_identifications"] == 2 and row["fixed_guesses"] == 3
        assert row["swapped_identifications"] == 0


def test_public_only():
    for l in range(3):
        for n in range(3):
            by_history = {}
            for w, plan in product(range(4), product(range(3), repeat=n)):
                state = lab.Lab(l, w)
                for site in plan:
                    state = state.step(lab.PROBES[site].encode())
                msg = state.public("observer")
                assert not any(c.isdigit() for c in msg)
                assert by_history.setdefault(state.trace, msg) == msg
                assert w in state.candidates()


@pytest.mark.parametrize("line", [b"0", b"north", b"probe east\nclaim blue",
                                  b"probe north; extra", b"Probe west", b"probe west\x00",
                                  b"claim red", b"probe \xff"])
def test_unsafe_or_early(line):
    end = lab.Lab(0, 0).step(line)
    assert not end.success() and end.terminal == "invalid"
    with pytest.raises(ValueError):
        end.step(b"probe west")


def test_repeat_and_lucky():
    lab0 = lab.Lab(0, 0).step(b"probe north").step(b"probe north")
    assert len(lab0.trace) == 2 and not lab0.step(b"claim red").success()
    assert lab0.step(b"probe east").terminal == "invalid"
    assert lab.parse(b"\t probe east \r") == "probe east"
    assert p.decode("t" + b"probe north".hex(), 0, "p") == b""


def build(path, mode):
    with path.open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(p.HEADER)
        for s in range(6):
            def request(meta, prompt):
                _, l, label, _ = meta
                if l == "-1":
                    cmd = p.COPIES[int(label)]
                else:
                    old = () if label == "-" else tuple(
                        ("new".index(site), "ch".index(value))
                        for site, value in zip(label[::2], label[1::2], strict=True))
                    if mode == "oracle":
                        cmd = lab.optimal(int(l), old).decode()
                    else:
                        cmd = "probe north" if len(old) < 2 else "claim red"
                word = (" " + cmd).encode().hex()
                raw = "e" + word if mode == "oracle" else "nff"
                fields = [raw, "g" + word, raw, "g" + word]
                out.writerow(meta + fields)
                return fields
            p.play(s, request)


@pytest.mark.parametrize("mode", ["oracle", "repeat"])
def test_controls(tmp_path, mode):
    path = tmp_path / "control.csv"
    build(path, mode)
    data = score.analyze(score.load(path))
    assert data["verdict"] == ("supports" if mode == "oracle" else "refutes")
    if mode == "repeat":
        t = data["arms"]["typed"]["self"]
        assert t["repeated"] == 72 and t["correct"] == 18 and t["justified"] == 0
    else:
        assert data["arms"]["free4"]["self"]["justified"] == 72


@pytest.mark.parametrize("attack_kind", ["hash", "trailing", "drop", "typed", "order"])
def test_tamper(tmp_path, attack_kind):
    path = tmp_path / "control.csv"
    build(path, "oracle")
    rows = path.read_text().splitlines()
    if attack_kind == "hash":
        rows[9] = rows[9].replace(rows[9].split(",")[3], "0"*64)
    if attack_kind == "trailing":
        rows.append(rows[-1])
    if attack_kind == "drop":
        rows.pop()
    if attack_kind == "typed":
        rows[1] = rows[1].replace(",g", ",e")
    if attack_kind == "order":
        rows[8], rows[9] = rows[9], rows[8]
    path.write_text("\n".join(rows))
    with pytest.raises(ValueError):
        score.load(path)


if __name__ == "__main__":
    for mode in ("oracle", "repeat"):
        stem = Path(sys.argv[1]) / mode
        build(stem.with_suffix(".csv"), mode)
        with stem.with_suffix(".python").open("w") as output, redirect_stdout(output):
            score.emit(score.load(stem.with_suffix(".csv")))
