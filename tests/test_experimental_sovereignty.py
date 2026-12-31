"""Separate reachable-world minimax search and physical fault injection."""

from functools import cache
from itertools import product

import pytest

from calibration.experimental_sovereignty import controller as ctl


def minimum(d, r, cap):
    # Each hypothesis records the current physical state and both unspent
    # budgets. No use of either controller, its updates or its formula.
    @cache
    def can(worlds, actions, writes):
        if all(good for good, _, _ in worlds):
            return True
        if not actions or not writes:
            return False
        after = frozenset(
            (success, left - int(not success), noise)
            for _, left, noise in worlds
            for success in (True, False)
            if success or left
        )
        if can(after, actions - 1, writes - 1):
            return True
        for reply in (False, True):
            seen = frozenset(
                (good, left, noise - int(reply != good))
                for good, left, noise in worlds
                if reply == good or noise
            )
            if not can(seen, actions - 1, writes):
                return False
        return True

    start = frozenset([(False, d, r)])
    value = next(k for k in range(1, 50) if can(start, k, cap or k))
    can.cache_clear()
    return value


def test_minimax():
    for d, r in product(range(4), repeat=2):
        assert minimum(d, r, None) == (2 * (d + r) + 1 if d else 1)
        assert minimum(d, r, d + 1) == (d * (r + 2) + r + 1 if d else 1)


def test_intermediate_caps():
    assert [minimum(2, 2, k) for k in (3, 4, 5)] == [11, 10, 9]


class NeedBit(Exception):
    """Request a choice for one still-fallible physical operation."""


def physical(policy, d, r, flips):
    # Rerun the actual controller on each prefix. A write replaces the
    # input latch with 10 (requested) or 01 (substituted), never a receipt.
    bits = iter(flips)
    left, noise = d, r
    state = 0
    writes = reads = 0

    def choose():
        bit = next(bits, None)
        if bit is None:
            raise NeedBit
        return bit

    def issue():
        nonlocal state, left, writes
        writes += 1
        wrong = bool(left) and choose()
        left -= int(wrong)
        state = 1 if wrong else 2
        return "delivered"

    def read():
        nonlocal noise, reads
        reads += 1
        lie = bool(noise) and choose()
        noise -= int(lie)
        return (state == 2) ^ lie

    policy(issue, read, d, r)
    assert state == 2
    return writes, reads


def replay(policy, d, r, choices=()):
    try:
        yield physical(policy, d, r, choices)
    except NeedBit:
        for choice in (False, True):
            yield from replay(policy, d, r, (*choices, choice))


def test_all_paths():
    for d, r in product(range(5), repeat=2):
        fast = list(replay(ctl.fast, d, r))
        scarce = list(replay(ctl.scarce, d, r))
        assert max(map(sum, fast)) == (2 * (d + r) + 1 if d else 1)
        assert max(map(sum, scarce)) == (d * (r + 2) + r + 1 if d else 1)
        assert max(w for w, _ in scarce) == d + 1


@pytest.mark.parametrize("policy", [ctl.fast, ctl.scarce])
def test_compromised_observation_boundary(policy):
    # An honest sensor behind the OR pair cannot tell 10 from 01.
    writes = []

    def issue():
        writes.append(1 if not writes else 2)
        return "delivered"

    def downstream():
        return bool(writes[-1] & 3)

    policy(issue, downstream, 1, 0)
    assert writes == [1]  # False acceptance when the sensor aliases the target.


def test_last_attempt_counterexample():
    for n in range(1, 33):
        correct = [True] * n
        failed = correct[:-1] + [False]
        fake = failed[:-1] + [not failed[-1]]
        assert fake == correct and not failed[-1]


@pytest.mark.parametrize("policy", [ctl.fast, ctl.scarce])
def test_contract(policy):
    def unexpected():
        raise AssertionError("unexpected call")

    for d, r in [(-1, 0), (0, -1), (True, 0), (0, 0.5)]:
        with pytest.raises((TypeError, ValueError)):
            policy(unexpected, unexpected, d, r)
    with pytest.raises(TypeError):
        policy(lambda: None, lambda: None, 1, 1)
    policy(lambda: None, unexpected, 0, 4)
