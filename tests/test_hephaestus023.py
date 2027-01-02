"""Checks from raw sensors, alternative implementations and hostile controls."""
from fractions import Fraction
from itertools import permutations
from pathlib import Path
import json

import pytest

from research.hephaestus023.attacks import attacks, drift
from research.hephaestus023.audit import CROSS, PAIRS, dot, raw_law, report, support
from research.hephaestus023.design import dual, invent, readout
from research.hephaestus023.machines import COLORS, ROWS, freeze, machine

ROOT = Path(__file__).resolve().parents[1] / "research/hephaestus023"


def test_frozen_design():
    assert json.loads(json.dumps(freeze())) == json.loads((ROOT / "plans.json").read_text())


def test_forward_oracle():
    checks = report()
    assert json.loads(json.dumps(checks)) == json.loads((ROOT / "report.json").read_text())
    assert checks["positive_redraws"] == 32 * 150
    assert checks["cheaper_suites_checked"] == 28192


def test_hostile_laws():
    out = attacks()
    assert json.loads(json.dumps(out)) == json.loads((ROOT / "attacks.json").read_text())
    assert out["uniform_marginal_escapes"] == 12
    for key in ("false_alarm_upper", "miss_upper"):
        assert Fraction(out["primary"][key]) < Fraction(1, 20)


def test_nonempty_word_and_anchors():
    for seed in range(32):
        for key, move in machine(seed).items():
            assert sorted(move) == list(range(12))
            assert move[-3:] == (9, 10, 11)
            assert support(machine(seed), key) == set(PAIRS)
    one = invent((0, 1), {"X": (0, 1)}, ((2, 1), (1, 2)))
    assert one["suite"] == ("X",) and one["cost"] == 1


def test_no_informative_control():
    ans = invent((0, 1, 0, 1), {"X": (0, 1, 3, 2)}, ((3, 1), (1, 3)))
    # Restrict to an idempotent map with every pair present.
    blind = invent((0, 1, 0, 1), {"X": (0, 1, 1, 0)}, ((3, 1), (1, 3)))
    assert ans["suite"] == ("XX",)
    assert blind["suite"] == () and blind["cost"] == blind["excluded"] == 0


@pytest.mark.parametrize("seed", [0, 2, 15, 30])
def test_relabel_both_instrument_and_states(seed):
    buttons = machine(seed)
    baseline = invent(COLORS, buttons, ROWS)
    reverse = tuple(reversed(range(12)))
    moves = {k: tuple(reverse[v[i]] for i in reverse) for k, v in buttons.items()}
    for perm in permutations(range(3)):
        colors = tuple(perm.index(COLORS[i]) for i in reverse)
        rows = tuple(ROWS[i][::-1] for i in perm)
        result = invent(colors, moves, rows)
        assert result["suite"] == baseline["suite"]
        for word in result["suite"]:
            before = readout(baseline["masks"][word], baseline["decoder"])
            after = readout(result["masks"][word], result["decoder"])
            assert after == before[::-1]


def test_aliasing_has_a_real_collision():
    alias = (ROWS[0], ROWS[0], ROWS[2])
    assert raw_law(alias[0], alias[1]) == raw_law(alias[0], alias[0])
    with pytest.raises(ValueError, match="dependent"):
        dual(alias)


def test_gain_is_not_a_pointwise_alarm():
    score = readout(238, dual(ROWS))
    assert set(i for i, x in enumerate(score) if x > 0)
    assert all(x > 0 for x in raw_law(ROWS[0], ROWS[0]))
    assert dot(score, raw_law(ROWS[0], ROWS[0])) == 0


def test_calibration_changes_response_law():
    new_rows = ((5, 1, 1), (1, 5, 1), (1, 1, 5))
    design = invent(COLORS, machine(2), new_rows)
    for w in design["suite"]:
        score = readout(design["masks"][w], design["decoder"])
        allowed = support(machine(2), w)
        for i, j in PAIRS:
            assert dot(score, raw_law(new_rows[i], new_rows[j])) == 49*((i, j) not in allowed)


def test_matched_marginals_do_not_prevent_escape():
    choices = drift(machine(2), ("AA", "AB", "BA"))
    for word, pi in choices.items():
        assert sorted(pi) == [0, 1, 2]
        points = set(enumerate(pi))
        assert points & CROSS and points <= support(machine(2), word)
    assert drift(machine(2), ("BBBBBBBBB",)) is None


def test_lossy_suite_without_any_complete_word():
    # Exploratory fixture shared with Irreversible.lean. The first action
    # merges starts of distinct labels, and no suffix can separate them.
    controls = {
        "A": (0, 8, 3, 4, 6, 1, 6, 0, 3, 9, 10, 11),
        "B": (7, 4, 2, 8, 1, 5, 4, 1, 7, 9, 10, 11),
    }
    for a, s, t in (("A", 0, 7), ("B", 1, 6)):
        assert COLORS[s] != COLORS[t] and controls[a][s] == controls[a][t]
        assert support(controls, a) == set(PAIRS)
    plan = invent(COLORS, controls, ROWS)
    assert plan["single"] is None and plan["excluded"] == 238
    assert plan["suite"] == ("AA", "AB", "BA")
    assert drift(controls, plan["suite"])


def test_unmodeled_bit_asymmetry_escapes_this_score():
    # All calibrated products give 01 and 10 equal weights for a fixed
    # second outcome. Break this invariant without changing any mask score.
    raw = list(raw_law(ROWS[1], ROWS[1]))
    raw[4] += 1
    raw[8] -= 1
    assert min(raw) > 0 and sum(raw) == 256 and raw[4] != raw[8]
    for i, j in CROSS:
        assert dot(raw, readout(1 << (3*i+j), dual(ROWS))) == 0
