from dataclasses import replace
from itertools import combinations, product

import pytest

from research.parallax.genesis.challenge import census
from research.parallax.genesis.discover import BUTTONS, back, invent, learn, separator, walk


SPLIT = {"a": (1, 0, 3, 2, 5, 4), "b": (2, 4, 1, 5, 3, 0), "B": (5, 2, 0, 4, 1, 3)}
RING = {"a": (3, 4, 5, 0, 1, 2), "b": (1, 2, 3, 4, 5, 0), "B": (5, 0, 1, 2, 3, 4)}


def returns(actions, w, at=0):
    i = at
    for button in w:
        i = actions[button][i]
    return i == at


@pytest.mark.parametrize("actions,expected", [(SPLIT, "abb"), (RING, None)])
def test_from_only_the_origin_bit(actions, expected):
    log = []

    def ask(w):
        log.append(w)
        return returns(actions, w)

    model = learn(ask, BUTTONS, limit=48)
    assert len(log) == len(set(log)) == 48
    assert len(model.names) == 6
    assert model.verify(ask, BUTTONS)
    assert invent(model) == expected
    if expected:
        bits = [ask(u + expected + back(u, BUTTONS)) for u in model.names]
        assert bits == [False, True, False, True, False, False]
    else:
        assert all(separator(model, i, j) is None for i, j in combinations(range(6), 2))


def test_all_short_tests_match_everywhere():
    for length in range(3):
        for w in product(BUTTONS, repeat=length):
            assert len({returns(actions, w, i) for actions in (SPLIT, RING)
                        for i in range(6)}) == 1


def test_origin_transport_including_failed_returns():
    ask = lambda w: returns(SPLIT, w)
    model = learn(ask, BUTTONS, limit=100)
    for i, u in enumerate(model.names):
        for letters in product(BUTTONS, repeat=4):
            w = "".join(letters)
            trial = u + w + back(u, BUTTONS)
            assert ask(trial) == (walk(model.edges, i, w) == i)
            assert ask(trial + back(trial, BUTTONS))


def test_query_limit_is_inconclusive():
    with pytest.raises(TimeoutError):
        learn(lambda w: returns(SPLIT, w), BUTTONS, limit=47)


def test_only_reachable_component_is_recovered():
    model = learn(lambda _: True, BUTTONS, limit=3)
    assert model.names == ("",)
    assert invent(model) is None


def test_false_certificate_fails():
    ask = lambda w: returns(SPLIT, w)
    model = learn(ask, BUTTONS, limit=100)
    # An absent negative comparison cannot certify distinct names.
    assert not model.verify(lambda w: True if ask(w) else None, BUTTONS)
    assert not replace(model, names=("",) * 6).verify(ask, BUTTONS)
    for bad in (0, -1, 100):
        edges = ({**model.edges[0], "a": bad}, *model.edges[1:])
        assert not replace(model, edges=edges).verify(ask, BUTTONS)


def test_refuse_unpaired_or_inconsistent_buttons():
    with pytest.raises(ValueError):
        learn(lambda _: True, {"a": "b"}, limit=10)
    with pytest.raises(ValueError):
        learn(lambda _: None, BUTTONS, limit=10)
    with pytest.raises(ValueError, match="inverse law"):
        learn(lambda w: len(w) % 3 == 0, {"a": "a"}, limit=20)


def test_all_small_pairs():
    assert census(1) == {"uniform": 1}
    assert census(2) == {"disconnected": 1, "uniform": 3}
    assert census(3) == {"disconnected": 10, "uniform": 8, 1: 18}
    assert census(4) == {"disconnected": 150, "uniform": 42, 1: 336, 2: 48}
