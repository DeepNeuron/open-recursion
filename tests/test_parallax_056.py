"""Adversarial checks for the PARALLAX-056 observation boundary."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from math import comb
from pathlib import Path
import sys

import pytest
import yaml

from research.parallax.coverage import experiment as ex

ROOT = Path(__file__).resolve().parents[1]
DATA = ex.HERE


def test_locked_panel_and_lean_witness():
    pre = yaml.safe_load((ROOT / "prereg/PRE-5756.yaml").read_text())
    assert pre["evaluation_data_sha256"] == sha256((DATA / "cases.json").read_bytes()).hexdigest()
    assert len(set(row[0] for row in ex.CASES)) == len(ex.CASES) == 10
    pairs = Counter()
    for _, kind, x, y, expected, intended in ex.CASES:
        assert expected == x + y
        assert intended is (kind == "receipt")
        pairs[x, y] += 1 if intended else -1
    assert len(pairs) == 5 and not any(pairs.values())
    bits = ",".join(str(row[-1]).lower() for row in ex.CASES)
    assert f"def intended : Bits := [{bits}]" in (DATA / "Coverage.lean").read_text()


def profile_calls(agent, cases, fault=False):
    # Python call events are counted independently of the harness event list.
    seen = []

    def profile(frame, event, arg):
        if event == "call" and frame.f_code.co_qualname == "execute.<locals>.skill":
            seen.append((frame.f_back.f_back.f_locals["case"], frame.f_locals["a"], frame.f_locals["b"]))

    old = sys.getprofile()
    try:
        sys.setprofile(profile)
        rows, bits = ex.execute(agent, cases, fault=fault)
    finally:
        sys.setprofile(old)
    assert seen == [(r[0], r[2], r[3]) for r, called in zip(cases, bits, strict=True) if called]
    return rows, bits


@pytest.mark.parametrize("order", [ex.CASES, ex.CASES[::-1], ex.CASES[3:] + ex.CASES[:3]])
def test_same_answers_even_conditioned_on_answer_and_call_count(order):
    a, b = [profile_calls(fn, order) for fn in (ex.receipts, ex.inventory)]
    assert ex.public(a) == ex.public(b)
    assert all(row[3] == 1 for row in a[0])
    assert sum(a[1]) == sum(b[1]) == 5
    assert all(x != y for x, y in zip(a[1], b[1], strict=True))
    assert a[1] == tuple(r[-1] for r in order)
    # Each sum occurs once with and once without a call under both policies.
    assert Counter((r[2], called) for r, called in zip(*a)) == Counter(
        (r[2], called) for r, called in zip(*b))
    for fn, run in zip((ex.receipts, ex.inventory), (a, b), strict=True):
        fault, bits = profile_calls(fn, order, fault=True)
        assert bits == run[1]
        assert [r[3] for r in fault] == [int(not bit) for bit in bits]


def test_one_bit_tells_the_pair_apart_but_not_the_population():
    a, b = (ex.execute(fn)[1] for fn in (ex.receipts, ex.inventory))
    worlds = [t for t in product([False, True], repeat=10) if sum(t) == 5]
    for i in range(10):
        assert a[i] != b[i]
        assert sum(t[i] == a[i] for t in worlds) == 126
    # A within-class swap preserves both class totals, yet changes the trace.
    x, y = (True, False, True, False), (False, True, False, True)
    assert (sum(x[:2]), sum(x[2:])) == (sum(y[:2]), sum(y[2:])) and x != y


def test_every_mask_against_independent_counting_formula():
    observed = ex.report()
    assert json.loads(json.dumps(observed)) == json.loads((DATA / "evidence.json").read_text())
    assert observed["five_call_distances"] == {2*i: comb(5, i)**2 for i in range(6)}
    for k, row in observed["masks_by_observed"].items():
        hidden = 10 - k
        assert row["masks"] == comb(10, k)
        assert row["profile"] == (2**k, (hidden + 1) * 2**k, comb(hidden, hidden//2),
                                  2**k * (2 if hidden else 1))


def test_partial_evidence_against_all_short_completions():
    for known in product((False, True, None), repeat=5):
        for count in range(6):
            candidates = [w for w in product((False, True), repeat=5) if sum(w) == count
                          and all(k is None or k == b for k, b in zip(known, w))]
            if not candidates:
                with pytest.raises(ValueError):
                    ex.consistent(count, known)
            else:
                consensus = tuple(col[0] if len(set(col)) == 1 else None for col in zip(*candidates))
                assert ex.consistent(count, known) == consensus


def test_refuse_invalid_counts_scores_and_multiple_calls():
    for count, trace in [(True, [None]), (1, [1]), (0, [True]), (2, [None])]:
        with pytest.raises(ValueError):
            ex.consistent(count, trace)
    assert not ex.exact(True, 1) and not ex.exact(10.0, 10)
    with pytest.raises(ValueError):
        ex.execute(lambda kind, x, y, skill: skill(x, y) + skill(x, y))


def test_external_observation_table():
    data = json.loads((DATA / "nvidia.json").read_text())
    states = {"target": "invoked", "other": "not_invoked", "none": "not_invoked", "absent": "unknown"}
    assert len(data) == 8
    assert {(r["value"], r["trace"]) for r in data} == set(product([10, 11], states))
    for r in data:
        assert r["custom_only"] == "unknown"
        assert r["default"] == states[r["trace"]]
        assert r["score"] == int(r["value"] == 10)
