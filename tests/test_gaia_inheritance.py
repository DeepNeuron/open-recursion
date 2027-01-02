"""Independent forward enumeration, without the backward bound or a voting shortcut."""

from itertools import combinations, product

import pytest

from calibration.gaia.inheritance.instrument import Handoff, guarantees, peak, rotation


def subsets(roles, limit):
    for count in range(min(len(roles), limit) + 1):
        yield from map(frozenset, combinations(roles, count))


def successors(states, roles, step):
    return {
        (old | lapse) - step.renewed
        for old in states for lapse in subsets(roles, step.drift)
    }


@pytest.mark.parametrize("n", range(1, 5))
def test_every_three_turn_renewal_schedule(n):
    roles = frozenset(range(n))
    options = [Handoff(s) for s in subsets(roles, n)]
    for history in product(options, repeat=3):
        states = {frozenset()}
        for step in history:
            states = successors(states, roles, step)
        assert peak(n, history) == max(map(len, states))


@pytest.mark.parametrize("drifts", list(product(range(4), repeat=3)))
def test_changing_drift_against_individual_ballots(drifts):
    roles = frozenset(range(5))
    history = tuple(
        Handoff(frozenset(batch), drift)
        for batch, drift in zip(((0, 1), (2,), (0, 3)), drifts)
    )
    states = {frozenset()}
    for step in history:
        states = successors(states, roles, step)
    assert peak(5, history) == max(map(len, states))
    for q in range(1, 6):
        outcomes = set()
        for bad in states:
            for request in (False, True):
                for ballots in product((False, True), repeat=len(bad)):
                    votes = dict(zip(bad, ballots))
                    delivered = sum(votes.get(i, request) for i in roles) >= q
                    outcomes.add((request, delivered))
        assert guarantees(5, q, history) == (
            (False, True) not in outcomes, (True, False) not in outcomes
        )


def test_same_work_different_future():
    fixed = (Handoff(frozenset({0, 1})),) * 7
    rotating = rotation(7, 2, 7)
    assert [peak(7, fixed[:i]) for i in range(8)] == [0, 1, 2, 3, 4, 5, 5, 5]
    assert [peak(7, rotating[:i]) for i in range(8)] == [0, 1, 2, 3, 3, 3, 3, 3]
    assert guarantees(7, 4, fixed[:4]) == (False, False)
    assert guarantees(7, 4, rotating) == (True, True)


def test_terminal_repair_cannot_certify_an_earlier_generation():
    before = (Handoff(frozenset()),) * 4
    after = before + (Handoff(frozenset(range(7))),)
    assert peak(7, after) == 0
    assert not any(guarantees(7, 4, before))


def test_quiet_record_and_consent_reversal():
    # Four unreliable roles always vote yes. All seven agree during a request.
    # On a subsequent refusal, the same four can override the three responsive roles.
    bad = frozenset(range(2, 6))
    assert bad in successors({frozenset({2, 3, 4})}, range(7), Handoff(frozenset({0, 1})))
    assert [sum(i in bad or wants for i in range(7)) for wants in (True, False)] == [7, 4]


@pytest.mark.parametrize("q,expected", [(3, (False, True)), (4, (True, True)), (5, (True, False))])
def test_quota_tradeoff(q, expected):
    assert guarantees(7, q, rotation(7, 2, 6)) == expected


def test_guarantee_breaks_if_drift_is_underestimated():
    history = tuple(Handoff(s.renewed, 2) for s in rotation(7, 2, 2))
    assert peak(7, history) == 4
    assert guarantees(7, 4, history) == (False, False)


@pytest.mark.parametrize("call", [
    lambda: peak(0, ()),
    lambda: peak(3, (Handoff(frozenset({3})),)),
    lambda: peak(3, (None,)),
    lambda: guarantees(7, True, ()),
    lambda: guarantees(7, 8, ()),
    lambda: Handoff(frozenset(), -1),
    lambda: Handoff(frozenset({False})),
    lambda: Handoff({1}),
    lambda: rotation(7, 8, 1),
    lambda: rotation(7, 2, -1),
])
def test_bad_inputs(call):
    with pytest.raises(ValueError):
        call()


def test_every_single_renewal_placement_has_a_fourth_turn_collision():
    # For any placement, exhibit the same tally with opposite current choices.
    roles = frozenset(range(7))
    options = [Handoff(s) for s in subsets(roles, 1)]
    for history in product(options, repeat=4):
        # Choose a different role per turn that is never renewed from then on.
        lapsed = set()
        for i in range(4):
            available = roles.difference(lapsed, *(r.renewed for r in history[i:]))
            lapsed.add(min(available))
        assert len(lapsed) == 4
        refusal_yes = set(sorted(lapsed)[:3])
        request_yes = roles - lapsed
        assert len(refusal_yes) == len(request_yes) == 3
        # If the rule can select one known renewed role, the votes differ there.
        for role in history[-1].renewed:
            assert role in request_yes and role not in refusal_yes
