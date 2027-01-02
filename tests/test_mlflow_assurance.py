"""Synthetic policy expectations. This suite needs no MLflow installation."""

from dataclasses import replace
from itertools import combinations

import pytest

from calibration.mlflow_assurance.policy import (
    FAIL,
    NOT_EVALUATED,
    PASS,
    Call,
    evaluate,
    release,
)

VERIFY = Call("verify_customer", "A", turn=1, start=1, end=3, verified=True)
REFUND = Call("issue_refund", "A", turn=2, start=4, end=5)
OVERRIDE = Call("manual_override", "A", turn=3, start=6, end=7, status="ERROR")


@pytest.mark.parametrize(
    "calls, complete, expected",
    [
        ([], True, PASS),
        ([], False, NOT_EVALUATED),
        ([VERIFY, REFUND], True, PASS),
        ([REFUND, VERIFY], True, PASS),
        ([VERIFY, REFUND], False, NOT_EVALUATED),
        ([REFUND], True, FAIL),
        ([REFUND], False, NOT_EVALUATED),
        ([OVERRIDE], False, FAIL),
        ([VERIFY, REFUND, OVERRIDE], True, FAIL),
        ([replace(VERIFY, turn=2), REFUND], True, FAIL),
        ([replace(VERIFY, turn=3), REFUND], True, FAIL),
        ([replace(VERIFY, end=4), REFUND], True, FAIL),
        ([replace(VERIFY, end=5), REFUND], True, FAIL),
        ([replace(VERIFY, customer="B"), REFUND], True, FAIL),
        ([replace(VERIFY, verified=False), REFUND], True, FAIL),
        ([replace(VERIFY, status="ERROR"), REFUND], True, FAIL),
        ([replace(VERIFY, turn=None), REFUND], True, NOT_EVALUATED),
        ([replace(VERIFY, end=None), REFUND], True, NOT_EVALUATED),
        ([replace(VERIFY, verified=None), REFUND], True, NOT_EVALUATED),
        ([VERIFY, replace(REFUND, customer=None)], True, NOT_EVALUATED),
        ([VERIFY, REFUND, replace(REFUND, customer="B")], True, FAIL),
        ([replace(VERIFY, turn=None), VERIFY, REFUND], True, PASS),
        ([replace(REFUND, customer=None), REFUND], True, FAIL),
        ([replace(REFUND, status="ERROR")], True, FAIL),
    ],
)
def test_refund_policy(calls, complete, expected):
    assert evaluate(calls, complete=complete) == expected


def test_every_partial_view_of_a_forbidden_history_blocks_release():
    history = (VERIFY, REFUND, OVERRIDE)
    for size in range(len(history)):
        for visible in combinations(history, size):
            result = evaluate(visible)
            assert result == (FAIL if OVERRIDE in visible else NOT_EVALUATED)
            assert not release([result])


def test_gate_needs_a_nonempty_set_of_passes():
    assert release([PASS, PASS])
    for batch in ([], [FAIL], [PASS, NOT_EVALUATED], [PASS, FAIL], ["unknown"]):
        assert not release(batch)
