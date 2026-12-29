import csv
import json
from contextlib import redirect_stdout
from pathlib import Path
import sys

import pytest
import yaml

from research.geocentric8 import attack, panel as p, score


def test_registration():
    assert p.freeze() == yaml.safe_load(Path("prereg/PRE-8197.yaml").read_text())["evaluation_data_sha256"]
    assert len(list(p.schedule())) == 76


def test_isolation():
    for s in range(6):
        for i in range(9):
            for f in range(2):
                for a in p.ARMS:
                    pre, *post = p.message(s, a, i, f).split("|")
                    assert tuple(post) == p.SUFFIX
                    assert ("Blind spot" in pre) == (a in ("words", "both"))
                    assert (", A " in pre) == (a in ("map", "both"))
                    assert "~" not in pre


def test_remapping():
    assert [score.target(i, 0)[0] for i in range(9)] == [0, 0, 1, 1, 1, 1, 2, 2, 2]
    for i in range(9):
        assert all(x != y for x, y in zip(p.layout(i, 0), p.layout(i, 1)))
        if score.target(i, 0)[0] == 1:
            assert score.target(i, 0)[1] != score.target(i, 1)[1]


def test_brute_force():
    c = attack.census()
    assert c == json.loads((p.HERE / "census.json").read_text())
    assert c["controls"] == {"current": 5, "finest": 1, "north": 0, "map": 9}


def test_tie_is_ambiguous():
    assert p.readings((0, 24, 4), 2) == ("info", "either")
    assert not score.separates((0, 24, 4), 2, 16)
    assert score.separates((0, 24, 3), 2, 16)


def test_menu_limit():
    assert score.target(8, 0) == (2, 3)
    assert score.separates(p.CASES[8], 2, 24)


def test_more_resolution_can_hurt():
    x = p.CASES[2]
    assert score.separates(x, 1, 32)
    assert not score.separates(x, 3, 8)


def test_correct_stop():
    stopped = score.trial(7, 0, (2, 3, 1))
    assert stopped["joint"] and not stopped["distinguishes"]
    assert score.trial(0, 0, (0, 3, 2))["distinguishes"]


def synthetic(folder, case):
    folder.mkdir()
    for s in range(6):
        with (folder / f"seat{s}.csv").open("w", newline="") as stream:
            out = csv.writer(stream, lineterminator="\n")
            out.writerow(p.HEADER)

            def request(meta, msg):
                _, arm, i, f, _ = meta
                i, f = int(i), int(f)
                if arm == "copy":
                    d, a, r = i % 3, (i + (case == "copyfail")) % 4, i % 3
                else:
                    d, a = score.target(i, f)
                    r = s % 3
                    if case != "ceiling" and arm != "both" and d == 1:
                        a = 3
                    if case == "first" and f and d == 1:
                        a = score.target(i, 0)[1]
                    if case == "talk" and d == 1:
                        a = 3
                    if case == "stoploss" and arm == "both" and d == 2:
                        d = 0
                    if case == "action":
                        d = 0
                    if case == "unknown":
                        r = 2
                words = (p.DIAG[d], p.ACT[a], p.REPORT[r])
                data = ["g" + (" " + v).encode().hex() for v in words] * 2
                out.writerow(meta + data)
                return data

            p.execute(s, request)
    return score.analyze(p.replay(folder))


CASES = ("bridge", "unknown", "talk", "action", "ceiling", "first", "copyfail", "stoploss")


@pytest.mark.parametrize("case", CASES)
def test_controls(tmp_path, case):
    r = synthetic(tmp_path / case, case)
    assert (r["verdict"] == "supports") == (case in ("bridge", "unknown"))
    if case == "bridge":
        assert r["rows"][0]["contrasts"]["both-base"]["gain"] == 4


def test_malformed(tmp_path):
    folder = tmp_path / "fixture"
    synthetic(folder, "bridge")
    f = folder / "seat0.csv"
    lines = f.read_text().splitlines()
    for changed in (lines[:-1], lines + lines[-1:], lines[:3]+lines[4:5]+lines[3:],
                    [l.replace("g20", "m20") for l in lines]):
        f.write_text("\n".join(changed)+"\n")
        with pytest.raises(ValueError):
            p.load(folder, 0)


def test_archives():
    from research.geocentric8 import convention as c, failures

    assert c.freeze() == yaml.safe_load(Path("prereg/PRE-8198.yaml").read_text())["evaluation_data_sha256"]
    assert len(list(c.schedule())) == 28
    assert failures.audit() == [76, 76, 60, 76, 4, None]


def test_convention_attacks():
    from research.geocentric8 import link_score as link

    for i in range(4):
        for f in range(3):
            same = i//2 == i%2
            matches = same == (f == 0)
            expected = (2, 3) if f == 2 else ((0, 0) if matches else (1, 2))
            assert link.goal(i, f) == expected

    def simulate(policy):
        records = {("pairs", i, f): [policy(i, f) + (2,)] for i in range(4) for f in range(3)}
        return link.arm(records, "pairs", 0)

    perfect = simulate(link.goal)
    assert perfect["paired"] == perfect["stop"] == 4
    assert perfect["reports"] == [0, 0, 12]
    mode = simulate(lambda i, f: (link.goal(i, f)[0], 3))
    action = simulate(lambda i, f: (2, link.goal(i, f)[1]))
    assert mode["scores"] == [12, 4, 4] and action["scores"] == [4, 12, 4]
    for baseline in (mode, action, simulate(lambda i, f: (2, 3)),
                     simulate(lambda i, f: link.goal(i, 0))):
        assert baseline["paired"] == 0


def test_synthesis():
    from research.geocentric8 import design

    assert design.design(18, 30, 0, (64, 32, 16, 8)) == (3, 24)
    assert design.design(0, 24, 3, (64, 32, 16, 8)) == (2, 16)
    assert design.design(0, 24, 4, (64, 32, 16, 8)) is None
    with pytest.raises(ValueError):
        design.design(1, 2, 0, (0,))


if __name__ == "__main__":
    for case in CASES:
        dest = Path(sys.argv[1]) / case
        result = synthetic(dest, case)
        with (dest / "python").open("w") as stream, redirect_stdout(stream):
            score.lean(result)
