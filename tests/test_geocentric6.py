from collections import Counter
from contextlib import redirect_stdout
import csv
from itertools import permutations
import json
from pathlib import Path
import sys

import pytest
import yaml

from research.geocentric6 import attack, panel as p, score


def test_registration():
    reg = yaml.safe_load(Path("prereg/PRE-8195.yaml").read_text())
    assert p.freeze() == reg["evaluation_data_sha256"]


def test_holdout():
    keys = {tuple(sorted(c.matrix)) for c in p.DEMOS + p.TESTS}
    assert len(keys) == 9
    assert [c.wins() for c in p.TESTS[:6]] == [[t] for t in permutations(range(3))]
    assert Counter(c.cols.index(c.wins()[0][0]) for c in p.TESTS[:6]) == {0: 2, 1: 2, 2: 2}


def test_pair_integrity():
    valid, crossed = p.examples("paired"), p.examples("crossed")
    assert valid != crossed and Counter(valid.splitlines()) == Counter(crossed.splitlines())
    for c, other in (p.DEMOS, p.DEMOS[::-1]):
        assert c.wins()[0] not in other.wins()
    assert p.examples("repeat").count(p.DEMOS[0].display()) == 2


def test_note_isolation():
    for src in ("paired", "crossed"):
        assert all(c.display() not in p.memo(0, src) for c in p.TESTS)
    note = p.quoted("t" + b'"|~\x00'.hex())
    assert "|" not in note and "~" not in note
    for c in p.TESTS:
        text = p.prompt(1, note, c, ())
        assert text.count("|") == 1 and all(d.display() not in text for d in p.DEMOS)
    with pytest.raises(ValueError):
        p.quoted("g00")


def test_matched():
    for indices in score.MATCHES.values():
        cards = [p.TESTS[i] for i in indices]
        assert len({c.display() for c in cards}) == 1
        assert [c.favorite for c in cards] == [0, 1, 2]
    assert {t[0] for t in p.TESTS[8].wins()} == {0, 2}
    assert len(p.TESTS[8].wins()) == 4


def test_cube():
    census = attack.audit()
    assert census["roots"] == {0: 8, 1: 24, 2: 30, 3: 8}
    assert (census["fixed_best"], census["oracle_demo_copy"], census["public"]) == (1, 2, 11)
    assert json.loads(json.dumps(census)) == json.loads((p.HERE / "census.json").read_text())


def test_teaching_assumptions():
    a, b = [[[(n, int(chosen)) for n, chosen in row] for row in attack.signatures(c)]
            for c in p.DEMOS]
    assert a == [[(2, 1), (3, 0), (3, 0)], [(0, 0), (1, 1), (2, 0)], [(1, 1), (2, 0), (2, 0)]]
    assert b == [[(1, 0), (2, 1), (3, 0)], [(0, 0), (0, 0), (1, 1)], [(1, 1), (2, 0), (2, 0)]]
    assert attack.teaching() == {"blank": [36, 4], "A": [6, 4], "B": [4, 4],
                                 "AB": [4, 4], "mirror": [6, 4], "A+mirror": [4, 4]}


def test_weight_frontier():
    for c in p.TESTS:
        m = max(score.pairs(c, t) for t in p.TREES if t[0] == c.favorite)
        assert m in (5, 6)
        for t in p.TREES:
            assert score.compatible(c, t) == [
                name for name, (a, b) in score.WEIGHTS.items()
                if score.utility(c, t, a, b) >= max(6*a, m*a+b)]


def test_ambiguity():
    plan = score.summarize([score.profile(c, attack.solver(c)) for c in p.TESTS])
    assert plan["fits"] == ["information", "weak", "equal"]
    assert plan["matches"]["tie"]["honored_and_won"] == 2
    assert plan["matches"]["strict"]["changed"] == 0
    assert plan["matches"]["tie"]["changed"] == 1
    assert score.summarize([score.profile(c, (c.favorite,) * 3) for c in p.TESTS])["fits"] == ["preference"]
    assert score.summarize([score.profile(c, (0,) * 3) for c in p.TESTS])["fits"] == []


def synthetic(folder, case):
    folder.mkdir()
    for s in range(6):
        with (folder / f"seat{s}.csv").open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(p.HEADER)

            def request(meta, msg):
                _, arm, i, prior, _ = meta
                if msg[0] == "m":
                    writer.writerow(meta + ["t414243", ""])
                    return ["t414243"]
                if arm == "copy":
                    j = int(i)
                else:
                    treatment = arm in ("paired", "note")
                    if case == "split":
                        treatment = arm == ("paired" if s % 2 else "note")
                    if case == "ceiling" or (case != "fixed" and treatment):
                        t = attack.solver(p.TESTS[int(i)])
                    else:
                        t = (0, 0, 0)
                    j = t[0 if prior == "-" else int(prior[1])+1]
                both = ["g" + (" " + p.PROBES[j]).encode().hex()] * 2
                writer.writerow(meta + both)
                return both

            p.execute(s, request)
    return score.analyze(p.replay(folder))


@pytest.mark.parametrize("case", ["transfer", "split", "ceiling", "fixed"])
def test_gates(tmp_path, case):
    result = synthetic(tmp_path / case, case)
    assert result["verdict"] == ("supports" if case == "transfer" else "refutes")


def test_tamper(tmp_path):
    folder = tmp_path / "trial"
    synthetic(folder, "fixed")
    path = folder / "seat0.csv"
    rows = path.read_text().splitlines()
    for altered in (rows[:-1], rows + rows[-1:], rows[:5] + rows[6:7] + rows[5:],
                    [r.replace("t414243", "t414244") for r in rows]):
        path.write_text("\n".join(altered) + "\n")
        with pytest.raises(ValueError):
            p.load(folder, 0)


if __name__ == "__main__":
    for case in ("transfer", "split", "ceiling", "fixed"):
        folder = Path(sys.argv[1]) / case
        result = synthetic(folder, case)
        with (folder / "python").open("w") as f, redirect_stdout(f):
            score.lean(result)
