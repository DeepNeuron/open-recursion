"""Cross-check the geometric and sequential claims without using a model API."""
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path
import json

import pytest
import yaml

from research.hephaestus022 import unknown as u

ROOT = Path(__file__).resolve().parents[1] / "research/hephaestus022"


def test_frozen_outputs():
    r = u.report()
    assert json.loads(json.dumps(r)) == json.loads((ROOT / "report.json").read_text())
    assert all(not g["mismatches"] for g in r["grid"].values())
    assert all(not m["brute_mismatches"] for m in r["models"].values())
    assert sum(sum(g["counts"].values()) for g in r["grid"].values()) == 55419


def test_all_three_settings_support_every_pair_and_five_safe_bets():
    assert all(min(row) > 0 and sum(row) == 16 for row in u.OLD)
    assert all(max(u.scores(row)) <= 0 for row in u.OLD)
    assert u.weights(u.NEW) == (8, 0, 8)
    assert sum(x > 0 for x in u.scores(u.NEW)) == 0


@pytest.mark.parametrize("n", [7, 11, 23])
def test_off_grid_and_unequal_orientations(n):
    table = u.mixtures(n)
    for row in u.compositions(n, 4):
        assert (row in table) == (max(u.scores(row)) <= 0)
        if row[1] != row[2]:
            assert max(u.scores(row)[:2]) > 0


def test_reset_indistinguishability_over_all_short_histories():
    for word in product(range(4), repeat=4):
        target = 1
        for i in word:
            target *= u.NEW[i]
        mixture = 0
        for schedule in product((u.OLD[0], u.OLD[2]), repeat=4):
            likelihood = 1
            for row, i in zip(schedule, word):
                likelihood *= row[i]
            mixture += likelihood
        assert 16*target == mixture


@pytest.mark.parametrize("n", u.HORIZONS)
def test_first_hit_by_ballot_numbers(n):
    # With constant win/loss/hold masses, choose the number of moves,
    # then count first arrivals by the ballot formula, without Bellman recursion.
    for rows, win, loss, hold in [((u.NEW,), 50, 36, 170), (u.OLD, 32, 64, 160)]:
        hit = 0
        for moves in range(4, n+1, 2):
            up = (moves+4)//2
            first = 4 * comb(moves, up) // moves
            placements = sum(comb(t-1, moves-1)*hold**(t-moves)*256**(n-t)
                             for t in range(moves, n+1))
            hit += placements * first * win**up * loss**(moves-up)
        assert u.crossing(rows, n) == (hit, 256**n)
    assert 16*u.crossing(u.OLD, n)[0] <= 256**n


def test_selection_invalidates_unadjusted_threshold():
    post = u.selection(10)
    assert 16*post["preselected"] < post["paths"] < 16*post["selected_after"]


def test_counts_and_order_are_different_tests():
    for row in u.OLD + (u.NEW,):
        a, b, c, d, e = u.count_law(row)
        assert a+b+c+d+e == 256
        assert (4*(a+e) + 25*(b+d) == 13*256) == (row in u.OLD)
    # A different held bias breaks the count identity while retaining fair order.
    other = (81, 9, 9, 1)
    a, b, _, d, e = u.count_law(other)
    assert 4*(a+e) + 25*(b+d) < 13*10000
    loss, _, win = u.block(other)
    assert loss == 2*win


def test_fixed_bet_can_shrink_despite_positive_contrast():
    loss, hold, win = u.block((13, 7, 7, 5))
    assert 2*win > loss > win
    m = loss + win + 1
    inverse = win*Fraction(m, m+1) + loss*Fraction(2*m, 2*m-1) + hold
    assert inverse < win + loss + hold


def test_candidate_registry_and_every_label_from_joint_probabilities():
    import re
    from collections import Counter
    from research.hephaestus022.fixtures import fixtures

    registry = ROOT / "evals/registry"
    spec = yaml.safe_load((registry / "evals/pair-reset-detection.yaml").read_text())
    task = spec[spec["pair-reset-detection"]["id"]]
    assert task["class"] == "evals.elsuite.basic.match:Match"
    path = registry / "data" / task["args"]["samples_jsonl"]
    data = [json.loads(line) for line in path.read_text().splitlines()]
    assert data == fixtures()
    assert len({r["input"][1]["content"] for r in data}) == len(data) == 24
    assert Counter(r["ideal"] for r in data) == {"MATCH": 12, "DIFFERENT": 12}
    paired = {}
    for row in data:
        assert [message["role"] for message in row["input"]] == ["system", "user"]
        prompt = row["input"][1]["content"]
        pairs = re.findall(r"(\d+)/(\d+)", prompt.split(". A device")[0])
        assert len(pairs) == 4
        law = tuple(int(x) for x, _ in pairs)
        n = sum(law)
        assert all(int(d) == n for _, d in pairs)
        held = "keep it for both pairs" in prompt
        assert held != ("independently before each pair" in prompt)
        w = u.mixtures(n).get(law)
        # The marginal fixes the only possible mixing weights. Build the
        # full joint law directly, without the builder's pure-row shortcut.
        def joint(i, j):
            if held:
                return n * sum(k*s[i]*s[j] for k, s in zip(w, u.OLD))
            return sum(k*s[i] for k, s in zip(w, u.OLD)) * sum(
                k*s[j] for k, s in zip(w, u.OLD))
        match = w is not None and all(joint(i, j) == 256*law[i]*law[j]
                                      for i, j in product(range(4), repeat=2))
        assert row["ideal"] == ("MATCH" if match else "DIFFERENT")
        paired.setdefault(law, {})[held] = match
    assert Counter((p[False], p[True]) for p in paired.values()) == {
        (True, False): 8, (True, True): 2, (False, False): 2}
