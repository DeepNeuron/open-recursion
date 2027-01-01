"""Synthetic checks of request attribution, without provider calls."""

from dataclasses import replace
from itertools import permutations, product

import pytest

from calibration.refund_evidence.evidence import Observation, Request, Status, classify


A = Request("provider", "merchant", "order42", "refundA")
B = replace(A, request_id="refundB")
AMOUNT = 5000


def test_equal_partial_refunds_can_hide_opposite_answers():
    first = [Observation(A, AMOUNT, Status.SUCCEEDED), Observation(B, AMOUNT, Status.PENDING)]
    second = [Observation(A, AMOUNT, Status.PENDING), Observation(B, AMOUNT, Status.SUCCEEDED)]

    def total(rows):
        return sum(row.amount_minor for row in rows if row.status is Status.SUCCEEDED)

    assert total(first) == total(second) == AMOUNT
    assert classify(B, AMOUNT, first) is Status.PENDING
    assert classify(B, AMOUNT, second) is Status.SUCCEEDED


@pytest.mark.parametrize("field", ["provider", "merchant", "order", "request_id"])
def test_same_amount_in_another_scope_is_not_evidence(field):
    other = replace(B, **{field: "other"})
    row = Observation(other, AMOUNT, Status.SUCCEEDED)
    assert classify(B, AMOUNT, [row]) is Status.UNKNOWN
    with pytest.raises(ValueError):
        replace(B, **{field: " "})


def test_timeout_and_no_match_are_not_failure():
    assert classify(B, AMOUNT, []) is Status.UNKNOWN
    assert classify(B, AMOUNT, [Observation(A, AMOUNT, Status.FAILED)]) is Status.UNKNOWN
    assert classify(B, AMOUNT, [Observation(B, AMOUNT, Status.FAILED)]) is Status.FAILED


def test_one_snapshot_is_invariant_to_row_order_and_repeated_delivery():
    states = (Status.PENDING, Status.SUCCEEDED, Status.FAILED)
    for left, right in product(states, repeat=2):
        rows = (Observation(B, AMOUNT, left), Observation(B, AMOUNT, right),
                Observation(A, AMOUNT, Status.SUCCEEDED))
        expected = left if left is right else Status.CONFLICT
        for ordering in permutations(rows):
            assert classify(B, AMOUNT, ordering) is expected
            assert classify(B, AMOUNT, ordering * 2) is expected


def test_amount_disagreement_even_with_matching_status():
    rows = [Observation(B, n, Status.SUCCEEDED) for n in (AMOUNT, AMOUNT + 1)]
    assert classify(B, AMOUNT, rows) is Status.CONFLICT
    assert classify(B, AMOUNT, reversed(rows)) is Status.CONFLICT


@pytest.mark.parametrize("invalid", [True, 0, -1, 1.5, "5000"])
def test_invalid_minor_units(invalid):
    with pytest.raises(ValueError):
        Observation(A, invalid, Status.SUCCEEDED)
    with pytest.raises(ValueError):
        classify(A, invalid, [])


@pytest.mark.parametrize("invalid", [Status.UNKNOWN, Status.CONFLICT, "SUCCESS"])
def test_unmapped_or_derived_states_are_not_input(invalid):
    with pytest.raises(ValueError):
        Observation(A, AMOUNT, invalid)
