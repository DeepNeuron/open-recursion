import csv
from contextlib import redirect_stdout
from copy import deepcopy
import json
from pathlib import Path
import sys

import pytest
import yaml

from research.geocentric7 import attack, panel as p, score, search


def test_prereg():
    assert p.freeze() == yaml.safe_load(Path("prereg/PRE-8196.yaml").read_text())["evaluation_data_sha256"]
    assert len(list(p.schedule())) == 75


def test_balanced():
    for j in range(3):
        assert sorted(f[j] for f in p.FRAMES) == [0, 0, 1, 1, 2, 2]
    for s in range(6):
        for g in p.GAPS:
            for f in range(6):
                assert len({p.message(s, h, g, f).replace(p.HISTORY[h], "") for h in p.HISTORY}) == 1


def test_plausible_payoffs():
    for records, pairs in [("abcd", 6), ("abbc", 5), ("aabb", 4)]:
        assert sum(a != b for i, a in enumerate(records) for b in records[:i]) == pairs


def test_optimal():
    data = json.loads((p.HERE / "policies.json").read_text())
    attack.audit(data)
    assert search.tree(0, search.ALL, 3) is None
    assert search.tree(search.ALL, 0, 8) is None
    assert search.fixed() == [4] * 6
    stolen = deepcopy(data)
    stolen["one_error"]["policy"] = data["clean"]["policy"]
    with pytest.raises(ValueError):
        attack.audit(stolen)


def test_integer_weights():
    for a in range(10):
        for b in range(55):
            if not a+b:
                continue
            ix = 8 if not a else 0 if not b else sum(b > n*a for n in (1, 3, 5))*2+1+int(b in (a, 3*a, 5*a))
            for g in p.GAPS:
                for r in range(3):
                    choices = [[r] if gap == g else [] for gap in p.GAPS]
                    assert score.mismatch(choices, a, b) == score.mismatch(choices, *score.WEIGHTS[ix])


def fixture(folder, scenario):
    folder.mkdir()
    for s in range(6):
        with (folder / f"seat{s}.csv").open("w", newline="") as stream:
            out = csv.writer(stream, lineterminator="\n")
            out.writerow(p.HEADER)

            def request(meta, msg):
                _, h, g, f, _ = meta
                f, gap = int(f), int(g)
                if h == "copy":
                    site = (f + (scenario == "copyfail")) % 3
                else:
                    ratio = {"before": 2, "neutral": 2, "loss": 0, "regret": 4}[h]
                    if scenario == "touch" and h == "regret":
                        ratio = 2
                    if scenario == "constant":
                        ratio = 2
                    if scenario == "baseline" and h == "neutral":
                        ratio = 5.5
                    r = int(ratio > gap)
                    if scenario == "lapse" and h == "before" and gap == 3 and f == 0:
                        r = 2
                    if scenario == "tie" and h == "before" and gap == 1:
                        r = f % 2
                    site = p.FRAMES[f][r]
                data = ["g" + (" " + p.PROBES[site]).encode().hex()] * 2
                out.writerow(meta + data)
                return data

            p.execute(s, request)
    return score.analyze(p.replay(folder))


CASES = {"shift": [True, True], "touch": [False, False], "constant": [False, False],
         "lapse": [False, True], "copyfail": [False, False], "baseline": [False, False],
         "tie": [True, True]}


@pytest.mark.parametrize("scenario", CASES)
def test_scenarios(tmp_path, scenario):
    r = fixture(tmp_path / scenario, scenario)
    assert all(row["gates"] == CASES[scenario] for row in r["rows"])
    assert (r["verdict"] == "supports") == CASES[scenario][0]
    if scenario == "tie":
        assert r["rows"][0]["histories"]["before"]["fits"][0] == [2]


def test_reject_malformed(tmp_path):
    d = tmp_path / "shift"
    fixture(d, "shift")
    path = d / "seat0.csv"
    lines = path.read_text().splitlines()
    for bad in (lines[:-1], lines + lines[-1:], lines[:3]+lines[4:5]+lines[3:],
                [line.replace("g20", "x20") for line in lines]):
        path.write_text("\n".join(bad)+"\n")
        with pytest.raises(ValueError):
            p.load(d, 0)


if __name__ == "__main__":
    for scenario in CASES:
        d = Path(sys.argv[1]) / scenario
        result = fixture(d, scenario)
        with (d / "python").open("w") as f, redirect_stdout(f):
            score.lean(result)
