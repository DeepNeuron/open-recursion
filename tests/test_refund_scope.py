"""Run with python -m pytest -q tests/test_refund_scope.py."""

from dataclasses import replace

import pytest

from calibration.refund_scope.refund import Effect, Request, Snapshot, Terms

REVIEWED = Terms("order-1", "customer-1", 4200, "USD")
CURRENT = Snapshot(REVIEWED, Effect.UNPAID)


@pytest.mark.parametrize("current, status", [
    (CURRENT, "dispatched"),
    (replace(CURRENT, note="Support reviewed"), "dispatched"),
    (replace(CURRENT, terms=replace(REVIEWED, amount_minor=5700)), "reapprove"),
    (replace(CURRENT, terms=replace(REVIEWED, recipient="customer-2")), "reapprove"),
    (replace(CURRENT, terms=replace(REVIEWED, order="order-2")), "reapprove"),
    (replace(CURRENT, terms=replace(REVIEWED, currency="CAD")), "reapprove"),
    (replace(CURRENT, effect=Effect.PAID), "already_refunded"),
    (replace(CURRENT, effect=Effect.UNKNOWN), "reconcile"),
])
def test_dispatch_uses_fresh_state(current, status):
    request = Request("r", REVIEWED, 10)
    request.answer("r", 1, True)
    assert request.dispatch(2, current) is (status == "dispatched")
    assert request.status == status
    request.answer("r", 3, True)
    assert not request.dispatch(4, CURRENT)
    assert request.status == status


@pytest.mark.parametrize("answer_time, dispatch_time", [(10, 10), (30, 30), (1, 10)])
def test_expiry_at_either_boundary(answer_time, dispatch_time):
    request = Request("r", REVIEWED, 10)
    request.answer("r", answer_time, True)
    assert not request.dispatch(dispatch_time, CURRENT)
    assert request.status == "expired"


def test_wrong_request_and_explicit_denial():
    request = Request("r", REVIEWED, 10)
    request.answer("other", 1, True)
    assert request.status == "pending"
    request.answer("r", 2, False)
    request.answer("r", 3, True)
    assert not request.dispatch(4, CURRENT)
    assert request.status == "denied"


def test_double_tap_before_dispatch_allows_only_one_intent():
    request = Request("r", REVIEWED, 10)
    request.answer("r", 1, True)
    request.answer("r", 2, True)
    assert [request.dispatch(t, CURRENT) for t in (3, 4)] == [True, False]
    assert request.status == "dispatched"


def test_no_answer_does_not_grant_permission():
    request = Request("r", REVIEWED, 10)
    assert not request.dispatch(2, CURRENT)
    assert request.status == "pending"
