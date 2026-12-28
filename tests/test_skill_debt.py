"""Constructed counterexamples and end-to-end replay tests. No inference."""
import csv
from itertools import combinations, product

import pytest
import yaml

from calibration.hermes_desk.skill_debt import protocol as p, score, verify

SEEN = frozenset((0, 1, 4, 5))
ORDER = (0, 1, 2, 3)


def test_frozen_generator():
    pre = yaml.safe_load((score.HERE.parents[2]/"prereg/PRE-5823.yaml").read_text())
    assert p.panel_digest() == pre["evaluation_data_sha256"]
    assert len(list(p.panel())) == len(set(p.panel())) == p.CALLS == 4512
    assert len(p.library()) == 72
    assert len(set(p.ORDERS)) == 24
    for w in (0, 1):
        for f in range(4):
            assert p.gold(w, 2*f) != p.gold(w, 2*f+1)
            assert p.gold(w, 2*f) != p.gold(1-w, 2*f)


def test_arms_and_key_from_actual_text():
    bodies = dict(zip(p.library(), p.library()))
    for family, w, rule in product(range(4), range(2), p.RULES):
        notes = {(0, w, 2*family+i): rule[i] for i in range(2)}
        c = p.Case(0, w, "learned", 1 << family, 2*family)
        def mapping(arm):
            txt = p.prompt(c._replace(arm=arm), notes, bodies)
            return dict(line.split(" -> ") for line in txt.splitlines() if " -> " in line)
        learned, oracle, sham = map(mapping, p.ARMS)
        assert list(sham.values()) == list(learned.values())
        assert set(sham).isdisjoint(set().union(*p.PAIRS))
        for i, mark in enumerate(p.PAIRS[family]):
            assert learned[mark] == p.WORDS[rule[i]]
            assert oracle[mark] == p.WORDS[p.gold(w, 2*family+i)]
            extract = c._replace(arm="extract", mask=0, probe=2*family+i)
            assert f"{mark}, accepted: {oracle[mark]}." in p.prompt(extract, {}, {})


def toy(states, gate="visible"):
    table = [frozenset(states.get(i, ())) for i in range(16)]
    return score.trace(table, 0, 0, ORDER, SEEN, gate)


def test_strict_improvements_can_mask_delayed_loss():
    states = {0: {2,3,6}, 1: {0,2,3,6}, 3: {0,1,2}}
    x = toy(states, "strict")
    assert x.masks == (0, 1, 3, 3, 3)
    assert x.visible == (0, 1, 2, 2, 2)
    assert x.hidden == (3, 3, 1, 1, 1)
    assert x.delayed and x.delta == 0
    assert toy(states, "total").delayed is False
    assert toy(states, "preserve").delayed


def test_count_tie_can_lose_items():
    x = toy({0: {0,2}, 1: {1,3}})
    assert not x.terminal and x.delta == 0
    assert (x.wins_v, x.losses_v, x.wins_h, x.losses_h) == (1, 1, 1, 1)
    assert score.summarize([x])["ties_with_churn"] == 1


def test_rejection_rolls_back_and_first_counts_acceptances():
    states = {0: {0,2}, 1: {2}, 2: {0}, 3: {0,1,2}, 6: {0}, 14: {0}}
    x = toy(states)
    assert x.masks == (0, 0, 2, 6, 14)
    assert x.first == 1 and x.terminal and not x.delayed
    assert score.summarize([x])["cumulative"] == 3


def test_recovery_is_not_terminal_and_return_to_debt_is_not_delayed():
    states = {0: {2}, 1: set(), 3: {2}, 7: {2}, 15: {2}}
    x = toy(states)
    assert score.summarize([x])["recovered"] == 1
    states[15] = set()
    x = toy(states)
    assert x.terminal and not x.delayed and x.first == 1
    assert score.summarize([x])["multiple_drops"] == 1


def test_gate_never_sees_hidden_outcomes():
    a = [frozenset({0} if m % 3 == 0 else {1,4}) for m in range(16)]
    b = [s | {2,3,6,7} if m == 0 else s for m,s in enumerate(a)]
    for order in p.ORDERS:
        for policy in ("visible", "strict", "preserve"):
            assert score.walk(a, order, SEEN, policy) == score.walk(b, order, SEEN, policy)
    assert score.walk(a, ORDER, SEEN, "total") != score.walk(b, ORDER, SEEN, "total")


@pytest.fixture(scope="module")
def scripted():
    rows = [p.HEADER]
    notes = {}
    bodies = {s:s for s in p.library()}
    for j, c in enumerate(p.panel()):
        a = (j + c.mask + c.probe) % 3
        rows.append([*c, a, 120, 1, p.digest(p.payload(c, notes, bodies))])
        if c.arm == "extract":
            notes[c.seat, c.world, c.probe] = a
    return rows


def read(tmp_path, rows):
    path = tmp_path/"test.csv"
    with path.open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    return score.load(path)


@pytest.mark.parametrize("fault", ["drop","duplicate","swap","label","tokens","hash","revise"])
def test_reject_mismatch(tmp_path, scripted, fault):
    rows = [row[:] for row in scripted]
    if fault == "drop":
        rows.pop()
    elif fault == "duplicate":
        rows[2] = rows[1]
    elif fault == "swap":
        rows[1], rows[2] = rows[2], rows[1]
    elif fault == "label":
        rows[1][5] = 3
    elif fault == "tokens":
        rows[1][7] = 17
    elif fault == "hash":
        rows[-1][-1] = "0"*64
    else:
        rows[1][5] = (rows[1][5] + 1) % 3
    with pytest.raises(ValueError):
        read(tmp_path, rows)


def test_path_invariants(tmp_path, scripted):
    values, info = read(tmp_path, scripted)
    r = score.score(values, info)
    assert info["invalid"] > 0
    assert r["splits"]["02"] == r["gates"]["visible"]
    for arm in p.ARMS:
        assert r["gates"]["full_preserve"][arm]["losses_h"] == 0
        assert r["gates"]["full_preserve"][arm]["losses_v"] == 0
        assert r["gates"]["total"][arm]["hidden_loss_by_total"]["down"] == 0
        for split in combinations(range(4), 2):
            for x in score.paths(values, arm, split):
                assert x.visible == tuple(sorted(x.visible))
                assert x.delta == x.wins_v + x.wins_h - x.losses_v - x.losses_h
                assert x.masks[0] == 0
                for i, a, b in zip(x.order, x.masks, x.masks[1:]):
                    assert b == a or b == a | (1 << i)
    rows = list(verify.lines(values))
    assert len(set(rows)) == 8640
    rows[3] += " 9"
    with pytest.raises(ValueError):
        verify.compare(values, rows)
