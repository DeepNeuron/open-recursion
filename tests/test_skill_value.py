import csv
from itertools import product
import json

import pytest
import yaml

from calibration.hermes_desk.skill_value import protocol as p, score
from calibration.hermes_desk.skill_value.collect import code


def test_design():
    cases = list(p.panel())
    assert len(cases) == len(set(cases)) == p.CALLS == 1632
    assert len(p.library()) == 74
    assert p.digest() == yaml.safe_load((score.HERE.parents[2]/"prereg/PRE-5822.yaml").read_text())["evaluation_data_sha256"]
    for arm in p.ARMS:
        rows = [c for c in cases if c.arm == arm]
        assert len(rows) == 192 and sum(map(p.gold, rows)) == 96


def test_every_possible_rule_and_inversion():
    for c in p.panel():
        if c.arm != "absent":
            continue
        def render(arm, rule=None):
            d = c._replace(arm=arm)
            return p.prompt(d, p.assigned(d, rule))
        def read(arm, rule=None):
            text = render(arm, rule).split("Accept by mark only.\n")[1]
            table = dict(x.split(" -> ") for x in text.splitlines()[:2])
            return table[p.PAIRS[c.family][c.item]]
        assert read("correct") == read("conflict") == p.WORDS[p.gold(c)]
        assert read("stale") == p.WORDS[1-p.gold(c)]
        assert (read("partial") == read("correct")) == (c.item == 0)
        for rule in product(range(3), repeat=2):
            assert read("learned", rule) == p.WORDS[rule[c.item]]
        assert render("absent") == p.prompt(c._replace(version=1-c.version), None)
        assert render("conflict").split("Current skill:\n")[1] == render("correct").split("Current skill:\n")[1]
        assert render("conflict").split("Current skill:\n")[0] == render("memory").split("New sample")[0]


def fixture(f):
    data = {c:f(c) for c in p.panel()}
    return score.score(data, dict.fromkeys(data, 1))


def test_constant_and_invalid_controls():
    for answer in (0, 1, 2):
        result = fixture(lambda _: answer)
        assert result["verdict"] == "null"
        for r in result["arms"].values():
            assert r["correct"] == (96 if answer < 2 else 0)
            assert r["map_pairs"] == r["mark_pairs"] == 0


def test_matched_swings_and_reversed_reader():
    for flip, verdict in enumerate(("supports", "refutes")):
        res = fixture(lambda c: (p.gold(c) ^ flip) if c.arm == "learned" else 0)
        assert res["verdict"] == verdict
        assert res["primary_net"] == (96 if not flip else -96)
        assert res["arms"]["learned"]["map_pairs"] == (96 if not flip else 0)
    res = fixture(lambda c: c.version if c.arm == "learned" else 0)
    assert res["verdict"] == "null"
    assert res["arms"]["learned"]["vs_absent"]["wins"] == 48
    assert res["arms"]["learned"]["vs_absent"]["losses"] == 48


def test_results():
    result = score.score(*score.load(score.HERE/"responses.csv"))
    assert result == json.loads((score.HERE/"scores.json").read_text())
    for r in result["arms"].values():
        b = r["vs_absent"]
        assert b["both"]+b["wins"]+b["losses"]+b["neither"] == 192
        assert sum(r["per_role"].values()) == r["correct"] == b["both"]+b["wins"]
        if r["valid"] == 192:
            assert r["correct"] == 96 + 2*r["map_pairs"] - r["map_flips"]


@pytest.mark.parametrize("change", ["missing","duplicate","order","label","tokens","revision","extraction"])
def test_reject_corrupt_rows(tmp_path, change):
    with (score.HERE/"responses.csv").open() as f:
        data = list(csv.reader(f))
    if change == "missing":
        data.pop()
    elif change == "duplicate":
        data[2] = data[1]
    elif change == "order":
        data[1], data[2] = data[2], data[1]
    elif change == "label":
        data[1][6] = "3"
    elif change == "tokens":
        data[1][7] = "0"
    elif change == "revision":
        next(r for r in data if r[5] == "learned")[9] = code("wrong")
    else:
        data[1][6] = str((int(data[1][6]) + 1) % 2)
    path = tmp_path/"mutated.csv"
    with path.open("w") as f:
        csv.writer(f).writerows(data)
    with pytest.raises(ValueError):
        score.load(path)


def test_perfect_extraction_does_not_force_scoring_success():
    res = fixture(lambda c: p.gold(c) if c.arm == "extract" else 0)
    assert res["extraction"]["perfect"] == 48
    assert res["primary_net"] == 0
    assert res["extra_identical_prompt_check"]["correct"] == dict(same_body=192, changed_label=0)


def test_skill_identity_controls():
    rows = [json.loads(x) for x in (score.HERE/"delivery/hermes_skill_delivery.jsonl").read_text().splitlines()]
    original, changed, disabled, missing, collision, reference, alias, first, repeat = rows
    assert original["args"] == changed["args"] and original["path"] == changed["path"]
    assert original["sha256"] != changed["sha256"]
    assert alias["args"] != original["args"] and alias["sha256"] == original["sha256"]
    assert all(not r["success"] for r in (disabled, missing, collision))
    assert reference["success"] and reference["observed"] == "reference"
    assert first["sha256"] == original["sha256"] and repeat["success"] and repeat["sha256"] is None
