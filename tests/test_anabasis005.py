"""Replay, controls and adversarial checks on the frozen ANABASIS-005 traces."""
import json

import pytest

from research.anabasis005 import audit, experiment as ex, infer


def read(name):
    return json.loads((ex.HERE / (name + ".json")).read_text())


def test_committed_replay_and_transfer():
    actual = audit.score(read("seed"), (ex.HERE / "forecast.json").read_bytes(), read("observed"))
    assert ex.canonical(actual) == (ex.HERE / "report.json").read_text()
    assert actual["seed_reference_mismatches"] == 0
    assert len(actual["settings"]) == 6
    assert (actual["words_per_setting"], actual["bits_per_setting"]) == (259, 2285)
    for row in actual["settings"].values():
        assert row["collisions"] == 8
        for k in ("joint", "integer", "cumulative"):
            assert row["errors"][k] == dict(bits=0, words=0)
        assert row["errors"]["stateless"] == dict(bits=124, words=115)


def test_private_nonidentification_and_pooled_control():
    data = read("seed")
    left, right = ({w: data[w] for w in panel} for panel in (ex.LEFT, ex.RIGHT))
    m = infer.learn(left, right)
    assert m["counts"] == {"left": [0, 8], "right": [0, 4], "pooled": [0, 1]}
    assert m["private_splits"] == {
        "left": dict(word="BAC", replies=["100", "101"]),
        "right": dict(word="AC", replies=["00", "01"])}
    assert infer.quotient(dict(reversed(list(data.items()))))[0] == m["machine"]
    assert infer.fits(data, 2) == {m["machine"]}


def test_symbol_permutation_preserves_predictions():
    data = read("seed")
    rename = str.maketrans("ABC", "CAB")
    m, _ = infer.quotient({w.translate(rename): y for w, y in data.items()})
    assert [infer.run(m, w.translate(rename)) for w in ex.PANEL] == read("forecast")["shared_forecast"]


def test_fails_closed():
    with pytest.raises(ValueError, match="seed keys"):
        ex.forecast({"AA": "00"})
    with pytest.raises(ValueError, match="conflicting"):
        infer.quotient({"A": "0", "AA": "11"})
    with pytest.raises(ValueError, match="unknown"):
        infer.quotient({"A": "0", "B": "1", "C": "0"})
    with pytest.raises(ValueError, match="commitment"):
        audit.score(read("seed"), (ex.HERE / "forecast.json").read_bytes() + b" ", read("observed"))


def test_one_flipped_measurement_is_visible():
    data = read("observed")
    data["32/60"] = "1" + data["32/60"][1:]  # first word AAAAA
    scores = audit.score(read("seed"), (ex.HERE / "forecast.json").read_bytes(), data)
    for k in ("integer", "joint"):
        assert scores["settings"]["32/60"]["errors"][k] == dict(words=1, bits=1)


def test_counts_and_finite_suffix_lose_information():
    machine = read("forecast")["model"]["machine"]
    for lag in (0, 1, 2, 257, 4096):
        u, v = ("BC" + "A"*lag, "CB" + "A"*lag)
        assert sorted(u) == sorted(v) and u[2:] == v[2:]
        assert infer.run(machine, u)[2:] == infer.run(machine, v)[2:]
        assert [infer.run(machine, w+"C")[-1] for w in (u, v)] == ["0", "1"]


def test_delayed_countermodel_beyond_budget():
    machine = read("forecast")["model"]["machine"]

    def delayed(w):
        y = infer.run(machine, w)
        return y if len(w) < 260 else y[:259] + str(1-int(y[259])) + y[260:]

    assert all(delayed(w) == y for w, y in read("seed").items())
    assert set(read("observed").values()) == {"".join(map(delayed, ex.PANEL))}
    assert delayed("A"*260) != infer.run(machine, "A"*260)
