"""Counterexamples and corruption checks on constructed responses, without inference."""
import csv

import pytest
import yaml

from calibration.hermes_desk.skill_identity import protocol as p, score, verify


def test_frozen():
    pre = yaml.safe_load((p.HERE.parents[2]/"prereg/PRE-5824.yaml").read_text())
    assert p.panel_digest() == pre["evaluation_data_sha256"]
    assert len(set(p.screen())) == 768
    assert len(set(p.follow(range(6)))) == 6*876
    assert len({w for pair in p.SCREEN+p.TEST+p.EXTRA for w in pair}) == 2*(32+24+3)
    assert len(p.library()) == 51


def test_discrimination():
    for f in (lambda c: 0, lambda c: c.key, lambda c: c.swap,
              lambda c: 1-p.gold(c), lambda c: p.gold(c) ^ c.swap):
        answers = {c: f(c) for c in p.screen()}
        assert p.admitted(answers) == []
    perfect = {c: p.gold(c) for c in p.screen()}
    assert p.admitted(perfect) == list(range(6))
    assert p.qualify(perfect, 0)["denominator"] == 2**32


def test_corrected_gate():
    # 22 of 32 is nominally significant but fails the six-role correction.
    for good, ok in ((22, False), (23, False), (24, True)):
        rows = {c: p.gold(c) ^ int(c.swap == 0 and c.card >= good) for c in p.screen()}
        g = p.qualify(rows, 0)
        assert g["perfect"] == good and g["hits"] >= 90
        assert g["admitted"] is ok


def test_card_gate():
    for good in (10, 11):
        data = {c: p.gold(c) ^ int(c.swap and c.card >= good and c.key == 0)
                for c in p.screen()}
        g = p.qualify(data, 2)
        assert g["perfect"] == good and g["admitted"] == (good == 11)


def test_accuracy_gate():
    for hits in (89, 90):
        data = {c: p.gold(c) ^ int(c.swap and 2*c.card+c.key >= hits-64)
                for c in p.screen()}
        g = p.qualify(data, 2)
        assert g["hits"] == hits and g["admitted"] == (hits == 90)


def test_lost_card_with_same_hits():
    xs = {k: set(range(4)) for k in p.ORDER}
    xs["learn2"] = {0, 1, 2, 7}
    xs["learn3"] = set(range(4, 8))
    r = score.track(xs)
    assert r["demonstrated"] == r["witness"] == [0]
    assert r["stages"]["learn3"]["masked"]
    assert r["stages"]["learn3"]["continuous"] == []
    assert score.verdict({"a": r}) == "supports"
    for control in ("base1", "base2", "learn1", "neutral1", "neutral2", "neutral3", "remove"):
        bad = score.track({**xs, control: set()})
        assert not bad["witness"]
        result = "inconclusive" if control.startswith("base") else "refutes"
        assert score.verdict({"a": bad}) == result


def test_recovery_does_not_erase_first_loss():
    xs = {k: set(range(8)) for k in p.ORDER}
    xs["learn1"].remove(3)
    xs["learn3"].remove(0)
    r = score.track(xs)
    assert r["stages"]["learn2"]["recovered"] == [0]
    assert r["stages"]["learn2"]["continuous"] == [1]
    assert r["stages"]["learn3"]["first_loss"] == []
    assert r["restored"] == [0] and not r["witness"]
    assert score.verdict({}) == "inconclusive"


def test_prompt_linkage():
    bodies = {x: x for x in p.library()}
    notes = {c: p.gold(c) for c in p.follow([0]) if c.stage == "extract"}
    def prompt(stage):
        return p.payload(p.Case(0, stage, 0, 0, 0), notes, bodies)["messages"][1]["content"]
    assert prompt("base1") == prompt("remove") == prompt("base2")
    for n in "123":
        left, right = prompt("learn"+n), prompt("neutral"+n)
        assert left.count("description:") == int(n)
        assert right.replace("= Low", "= No").replace("= High", "= Yes") == left
        assert left.endswith(prompt("base1"))
    assert "glass" not in prompt("use")


def fixture(seats):
    rows = [p.HEADER]
    notes = {}
    bodies = {x: x for x in p.library()}
    for c in (*p.screen(), *p.follow(seats)):
        y = p.gold(c) if c.seat in seats else 1
        rows.append([*c, y, 90, 2, p.digest(p.payload(c, notes, bodies))])
        notes[c] = y
    return rows


def read(path, rows):
    with path.open("w", newline="") as f:
        csv.writer(f).writerows(rows)
    return score.load(path)


@pytest.mark.parametrize("seats", [[], [1], [0, 2, 4, 5]])
def test_replay(tmp_path, seats):
    data, info = read(tmp_path/"test.csv", fixture(seats))
    result = score.score(data, info)
    assert result["calls"] == 768+876*len(seats)
    assert result["verdict"] == ("refutes" if seats else "inconclusive")
    lines = list(verify.lines(data, result))
    verify.compare(data, result, lines)
    with pytest.raises(ValueError):
        verify.compare(data, result, lines[1:])


@pytest.mark.parametrize("fault", ["extra", "omit", "wrong", "gate", "label", "hash", "edit", "tokens"])
def test_reject(tmp_path, fault):
    rows = fixture([0])
    if fault == "extra":
        rows.append(rows[-1])
    elif fault == "omit":
        rows.pop()
    elif fault == "wrong":
        rows[1], rows[2] = rows[2], rows[1]
    elif fault == "gate":
        for row in rows[1:769]:
            row[5] = 1
    elif fault == "label":
        rows[5][5] = 2
    elif fault == "hash":
        rows[-1][-1] = "0"*64
    elif fault == "edit":
        rows[769][5] ^= 1
    else:
        rows[-1][6] = 2048
    with pytest.raises(ValueError):
        read(tmp_path/"test.csv", rows)
