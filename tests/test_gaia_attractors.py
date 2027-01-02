"""Check the formula against a separate bounded game tree with all legal moves."""

from functools import lru_cache
from itertools import product

import pytest

from calibration.gaia.attractors.instrument import Commons, Response, State


def game(budget, growth):
    @lru_cache(None)
    def wins(x, voluntary, forced, rounds):
        if x == 0:
            return True
        if rounds == 0:
            return False
        # No policy, transition helper, basin formula or monotonicity shortcut.
        for a in range(growth + 1):
            if not any(
                wins(x + a - d - u - f, voluntary - u, forced - f, rounds - 1)
                for d in range(max(0, budget - x) + 1)
                for u in range(voluntary + 1)
                for f in range(forced + 1)
                if d + u + f <= x + a
            ):
                return False
        return True

    return wins


@pytest.mark.parametrize("budget,growth", list(product(range(7), range(4))))
def test_adaptive_game(budget, growth):
    world = Commons(budget, growth)
    wins = game(budget, growth)
    for x, v, f in product(range(6), range(4), range(3)):
        assert wins(x, v, f, x + 1) == (v + f >= world.aid_needed(x))


@pytest.mark.parametrize("budget,growth", list(product(range(7), range(4))))
def test_witness_against_all_growth_sequences(budget, growth):
    world = Commons(budget, growth)
    for x in range(7):
        initial = State(x, world.aid_needed(x))
        frontier = {initial}
        for _ in range(x + 1):
            successors = set()
            for state in frontier:
                for a in range(growth + 1 if state.active else 1):
                    after = world.recover_step(state, a)
                    assert after.extracted == 0
                    assert not state.active or after.active < state.active
                    successors.add(after)
            frontier = successors
        assert all(state.active == 0 for state in frontier)


def test_same_activity_history_different_sources():
    world = Commons(6, 2)
    gift, levy = State(4, 1), State(4, 1)
    for response in (Response(2, 1), Response(3), Response(4)):
        gift = world.step(gift, 2, response)
        levy = world.step(levy, 2, Response(response.ordinary, taken=response.donated))
        assert gift.active == levy.active
    assert gift == State(0)
    assert levy == State(0, reserve=1, extracted=1)
    assert world.step(levy, 0, Response()) == levy


def test_boundary_stalemate_and_overload():
    world = Commons(6, 2)
    assert world.radius == 3
    assert world.step(State(4), 2, Response(2)) == State(4)
    assert world.step(State(5), 2, Response(1)) == State(6)
    assert [world.aid_needed(x) for x in range(3, 9)] == [0, 1, 3, 5, 6, 7]
    with pytest.raises(ValueError):
        world.recover_step(State(5, 2), 2)
    # A favorable round can still succeed outside the guaranteed basin.
    assert world.step(State(4), 0, Response(2)) == State(2)


@pytest.mark.parametrize("state,a,response", [
    (State(0), 1, Response()),
    (State(1), 3, Response()),
    (State(5), 1, Response(2)),
    (State(1), 0, Response(donated=1)),
    (State(1), 0, Response(taken=2)),
    (State(2), -1, Response()),
])
def test_illegal_steps(state, a, response):
    with pytest.raises(ValueError):
        Commons(6, 2).step(state, a, response)


@pytest.mark.parametrize("bad", [-1, True, 1.5, None])
def test_invalid_units(bad):
    for constructor in (lambda: Commons(6, bad), lambda: State(bad), lambda: Response(taken=bad)):
        with pytest.raises(ValueError):
            constructor()


def test_same_pulse_different_spacing():
    world = Commons(6, 2)

    def residuals(spacing):
        x = 0
        for _ in range(3):
            x = world.peak_residual(x + 3, spacing)
            yield x

    assert list(residuals(1)) == [2, 6, 11]
    assert list(residuals(2)) == [0, 0, 0]


def test_pulse_reset_matches_game_and_accumulation_bound():
    for budget, growth in product(range(7), range(4)):
        world = Commons(budget, growth)
        wins = game(budget, growth)
        for pulse, rounds in product(range(6), range(5)):
            first = world.peak_residual(pulse, rounds)
            assert (first == 0) == wins(pulse, 0, 0, rounds)
            residual = 0
            for n in range(1, 9):
                residual = world.peak_residual(residual + pulse, rounds)
                if first:
                    assert residual >= n * first
                else:
                    assert residual == 0
