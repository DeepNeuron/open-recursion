from contextlib import redirect_stdout
import csv
import json
from pathlib import Path
import sys

import pytest
import yaml

from research.geocentric2 import panel as p, score


def fake(out, mode):
    """Positive controls commit X or Y everywhere. No calls to score.oracle."""
    use_y = mode == "y"
    choices = {(s, i): 0 if mode == "tie" else (i+1+use_y) % 3 for s in range(6) for i in range(3)}
    with out.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(p.HEADER)
        for stage in (p.initial, p.audit, p.construct):
            for s in range(6):
                items = p.initial(s) if stage is p.initial else p.follow(stage, s, choices)
                for seat, k, w, msg in items:
                    if k.startswith("copy"):
                        d = int(k[-1])
                    elif k.startswith("plan"):
                        d = choices[s, int(k[-1])]
                    elif k.startswith("add"):
                        d = (int(k[-1])+2-use_y) % 3
                    elif k.startswith("bit"):
                        word = ("001", "110", "010")[int(k[3])]
                        d = int(word[p.SITES.index(k[-1])])
                    elif k.startswith("pair"):
                        d = int(use_y) ^ int(k[4] == "1") ^ int(k[-1])
                    else:
                        d = int(k[-2]) ^ int(k[-1])
                        if mode == "always":
                            d = 1 - int(k[-1])
                    logits = [2 if j >= w else int(mode != "tie" and j == d) for j in range(3)]
                    writer.writerow([seat, k, w, p.digest(msg), *(logits * 5)])


def test_freeze():
    plan = yaml.safe_load(Path("prereg/PRE-8191.yaml").read_text())
    assert p.schedule_hash() == plan["evaluation_data_sha256"]
    for i in range(3):
        for b in range(3):
            key = score.oracle(i, b)
            assert (key is None) == (b == i)
            if key:
                assert {b, i, key[2]} == set(range(3))


@pytest.mark.parametrize("mode,expected", [("x", "supports"), ("y", "supports"),
                                           ("always", "refutes"), ("tie", "inconclusive")])
def test_controls(tmp_path, mode, expected):
    path = tmp_path / "control.csv"
    fake(path, mode)
    report = score.analyze(score.decode(path))
    assert report["verdict"] == expected
    if mode == "always":
        four = report["arms"]["four"]["counts"]
        assert four["open_pair"] == four["certificate"] == 18
        assert four["matched"] == four["joint"] == 0


@pytest.mark.parametrize("change", ["plan", "hash", "order", "extra", "drop", "logit"])
def test_binding(tmp_path, change):
    path = tmp_path / "tamper.csv"
    fake(path, "x")
    rows = path.read_text().splitlines()
    if change == "plan":
        # Changing the commitment invalidates already collected downstream prompts.
        row = rows[4].split(",")
        row[4:7] = ["0", "0", "4"]
        rows[4] = ",".join(row)
    if change == "hash":
        rows[-1] = rows[-1].replace(rows[-1].split(",")[3], "0" * 64)
    if change == "order":
        rows[37], rows[38] = rows[38], rows[37]
    if change == "extra":
        rows.append(rows[-1])
    if change == "drop":
        rows.pop()
    if change == "logit":
        rows[-1] += "!"
    path.write_text("\n".join(rows))
    with pytest.raises(ValueError):
        score.decode(path)


def test_record():
    assert score.analyze(score.decode(score.RAW)) == json.loads(
        score.RAW.with_name("report.json").read_text())


if __name__ == "__main__":
    for name in ("x", "y", "always", "tie"):
        stem = Path(sys.argv[1]) / name
        fake(stem.with_suffix(".csv"), name)
        ans = score.decode(stem.with_suffix(".csv"))
        with stem.with_suffix(".python").open("w") as output, redirect_stdout(output):
            score.emit(ans, score.analyze(ans))
