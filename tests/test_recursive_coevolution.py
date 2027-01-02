"""Adversarial cases and full replay for PRE-9681."""

import json
from pathlib import Path

from research.recursive_coevolution import audit


def test_exact_grid_and_committed_report():
    counts = audit.grid()
    ladder = audit.ladder()
    report = Path(audit.__file__).with_name("report.json")
    assert json.loads(report.read_text()) == {"grid": counts, "ladder": ladder}
    assert counts["starts"] == 2 * 4 * 16 * 256
    assert counts["policy_mismatches"] == counts["stabilization_mismatches"] == 0
    assert counts["perpetual_by_policy"] == counts["two_rounds"] == 7008
    assert counts["one_round_false_admissions"] == 1056
    assert counts["foresight_false_admissions"] == 320
    assert counts["no_terminal_check_false_admissions"] == 0
    assert ladder["one_sided"] == 56
    assert ladder["reciprocal"] == 8
    assert ladder["full_errors"] == ladder["withholding_errors"] == ladder["feedback_errors"] == 0


def test_frontier_feedback_and_one_sided_catch_up():
    own, peer = {0, 1}, {0, 1}
    left, right = audit.exchange(own, peer), audit.exchange(peer, own)
    assert left == right == {0, 1, 2}
    assert audit.exchange(left, right) == audit.exchange(right, left) == {0, 1, 2, 3}
    assert audit.exchange(left, peer) == left
    assert audit.exchange(own, right) == left
    assert audit.exchange(left, set()) == left


def test_choose_before_disturbance():
    # Only mode zero is safe. Each offer fails against a different shock.
    game = audit.decode(1, 3, 0b0110)
    assert audit.step(game, game.safe, foresight=True) == {0}
    assert audit.step(game, game.safe) == set()
    assert audit.direct(1, 3, 0b0110) == set()


def test_terminal_check_matters_before_stabilization():
    game = audit.decode(1, 1, 3)
    assert audit.step(game, audit.BITS) == {0}
    assert audit.step(game, game.safe) == set()


def test_policy_can_adapt_to_mode_without_seeing_next_shock():
    # Only offer q works at q. Both modes are reachable on each round.
    game = audit.decode(3, 9, 0b10000010)
    assert game.rows == (((0, 1), None), (None, (0, 1)))
    assert audit.direct(3, 9, 0b10000010) == {0, 1}


def test_one_more_mode_defeats_two_round_rule():
    game = audit.Game(frozenset(range(3)), (((1, 1), None), ((2, 2), None), (None, None)))
    one = audit.step(game, game.safe)
    two = audit.step(game, one)
    assert two == {0}
    assert audit.step(game, two) == set()
