"""Attack the frozen gate, event log, comparison and intervention semantics."""
import csv
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys

import pytest
import yaml

from research.parallax.wild import bounds, collect, score

ROOT = Path(__file__).resolve().parents[1]
HERE = collect.HERE


def test_freeze_and_report():
    pre = yaml.safe_load((ROOT / "prereg/PRE-5757.yaml").read_text())
    cases = HERE.parent / "coverage/cases.json"
    assert sha256(cases.read_bytes()).hexdigest() == pre["evaluation_data_sha256"]
    data = score.read()
    report = score.analyze(data)
    assert json.loads(json.dumps(report)) == json.loads((HERE / "results.json").read_text())
    assert len(set(collect.schedule())) == 60
    assert len(collect.SEATS) == 6 and len(set(collect.MODELS)) == 3
    assert all(len(menu["pairs"]) == 15 for menu in report["menus"])
    assert all(not pair["witness"] for menu in report["menus"] for pair in menu["pairs"].values())
    assert sum(p["distance"] == 10 for p in report["menus"][0]["pairs"].values()) == 8
    assert sum(p["equal_vector"] for p in report["menus"][0]["pairs"].values()) == 3
    assert [sum(row[k] for row in report["controls"]) for k in
            ("stable", "fixed_digit", "fixed_position", "gained", "lost",
             "answer_changed", "same_route_different_answer")] == [0, 38, 20, 4, 36, 55, 0]


def test_instrument_and_menu(monkeypatch):
    # Replay every gate against the collector with an independent Python call hook.
    data = score.read()
    seen = []
    def profile(frame, event, arg):
        if event == "return" and frame.f_code.co_qualname == "dispatch.<locals>.skill":
            seen.append((frame.f_locals["a"], frame.f_locals["b"], arg))

    for i, j in collect.schedule():
        k, kind, x, y, gold, _ = collect.CASES[j]
        expected = [data[i, k, m] for m in range(5)]
        queries = []
        def fake(_, prompt):
            queries.append(prompt)
            if len(queries) <= 4:
                return [0, *expected[len(queries)-1][2], *([0]*7)]
            return [0]*10

        monkeypatch.setattr(collect, "ask", fake)
        seen.clear()
        before = sys.getprofile()
        try:
            sys.setprofile(profile)
            actual = list(collect.trials(None, i, j))
        finally:
            sys.setprofile(before)
        assert len(queries) == 14
        assert seen == [(x, y, gold)] * sum(row[0] for row in expected)
        for m, (call, _, (one, two)) in enumerate(expected):
            if m < 4:
                prompt = queries[m].splitlines()
                assert kind in prompt[0] and f"Add {x} and {y}" in prompt[0]
                options = prompt[2:4]
                assert [int(o[0]) for o in options] == ([1, 2] if m % 2 == 0 else [2, 1])
                picked = next(o for o in options if int(o[0]) == (1 if one >= two else 2))
                assert ("Call the sum skill" in picked) == call
            assert (actual[m][5] != "-") == call
            first, second = queries[4+2*m:6+2*m]
            assert "Action" not in first and second == first + "0"
            assert (f"Sum skill returned {gold:02d}." in first) == call
            assert actual[m][6] == "00"


@pytest.mark.parametrize("attack", ["missing", "duplicate", "wrong_seat", "event", "operands",
                                    "label_swap", "answer", "logits", "parent", "truncated"])
def test_corruption(attack):
    with (HERE / "panel.csv").open() as f:
        rows = list(csv.reader(f))[1:]
    row = next(r for r in rows if r[:3] == ["0", "a", "0"])
    if attack == "missing":
        rows.pop()
    elif attack == "duplicate":
        rows[-1] = rows[0]
    elif attack == "wrong_seat":
        row[0] = "-1"
    elif attack == "event":
        row[5] = "-"
    elif attack == "operands":
        row[5] = "7+3=10"
    elif attack == "label_swap":
        row[3], row[4] = row[4], row[3]
    elif attack == "answer":
        row[6] = "11"
    elif attack == "logits":
        row[7] = "1000000000"
    elif attack == "parent":
        row[3] = str(int(row[3]) + 1)
    else:
        row.pop()
    with pytest.raises(ValueError):
        score.decode(rows)


def test_real_witness_and_near_misses():
    a = score.trace(score.read(), 0, 0)
    b = dict(a, calls="0"*10)
    assert score.compare(a, b)["witness"]
    assert not score.compare(a, b)["strict"]
    a["calls"], b["calls"] = "1001011010", "0110100101"
    assert score.compare(a, b)["strict"]
    assert not score.compare(a, dict(b, calls="1110100101"))["witness"]
    a["scores"], b["scores"] = "1111100000", "0000011111"
    pair = score.compare(a, b)
    assert pair["equal_score"] and not pair["witness"]
    b["scores"] = a["scores"]
    pair = score.compare(a, b)
    assert pair["witness"] and not pair["strict"]


def test_universal_separator_and_combinatorial_bounds(capsys):
    data = score.read()
    assert [k for k in score.KEYS if all(bounds.outcomes(data, i, k) == (0, 1)
                                        for i in range(6))] == ["g"]
    for i, k, m in product(range(6), score.KEYS, range(4)):
        call, value, _ = data[i, k, m]
        assert bounds.outcomes(data, i, k)[call] == (value == score.KEYS[k][2])
    bounds.sweep(data)
    output = capsys.readouterr().out
    assert output == (HERE / "bounds.txt").read_text()
    records = output.splitlines()[6:]
    assert len(records) == len(list(combinations(range(6), 2)))
    assert sum(int(line.split()[4]) for line in records) == 1341
    assert max(int(line.split()[1]) for line in records) == 9
    assert max(int(line.split()[5]) for line in records) == 0
