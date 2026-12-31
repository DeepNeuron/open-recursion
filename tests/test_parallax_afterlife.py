import json
from math import comb
from pathlib import Path

from research.parallax.afterlife import experiment as e


def test_frozen_summary_and_sharp_capacity():
    expected = json.loads(Path(e.__file__).with_name("counts.json").read_text())
    assert json.loads(json.dumps(e.summary())) == expected
    assert sum(v["total"] for v in expected["capacity"].values()) == 6**6
    for k in range(1, 7):
        row = expected["capacity"][str(k)]
        assert row["best"] == 96 + 16*k
        assert row["maximizers"] == comb(6, k) * k**(6-k)


def test_reader_and_counterfeit():
    for p in e.BITS:
        table = e.infer(p)
        assert all(table[a, b] == (p if a == b else 1-p) for a, b in e.READINGS)
        assert all((b ^ p) == label for (_, b), label in e.demos(p).items())
        assert all((b ^ p) != table[1, b] for b in e.BITS)


def test_no_target_information_and_conditional_opponents():
    assert all(n == 2*k for *_, n, k in e.balances())
    for i, q, p, v, n, k in e.conditional():
        assert n == 4
        assert k == (n * e.infer(p)[e.READINGS[v]] if i == q else 2)


def test_complement_attack():
    for i in range(6):
        for w in e.WORLDS:
            assert (e.truth(0, w, i) == e.truth(0, w, 5-i)) == (sum(w) % 2 == 0)


def test_full_experiment():
    for _, size, hits, score in e.routes():
        assert hits <= size
        assert score == 96 + 16*hits
