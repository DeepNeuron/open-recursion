"""Counterexamples and positive controls for delegated discretion."""
from dataclasses import replace
import pytest

from research.finance003.challenge import audit
from research.finance003.model import Leg, Mandate, extremes, permits, refines

M = Mandate(0, 10, 10, 2, 5, 3)
X = Leg(0, 5, 5, 2)


@pytest.mark.parametrize("plan, expected", [
    ((), False),
    ((X,), False),  # within cap, short of exact instruction
    ((X, X), True),
    ((replace(X, units=10, tick=3),), True),
    ((X, replace(X, price=4)), True),
    ((X, replace(X, units=6)), False),  # each under the cap, total over
    ((replace(X, units=2),) * 5, False),
    ((replace(X, price=4), replace(X, price=6)), False),  # average masks breach
    ((X, replace(X, tick=4)), False),
    ((X, replace(X, key=1)), False),  # substitute instrument
    ((X, replace(X, key=2)), False),  # substitute objective
])
def test_plan(plan, expected):
    assert permits(M, plan) is expected


def test_same_plan_does_not_imply_same_discretion():
    wide = replace(M, minimum=1)
    assert permits(wide, (X, X)) and permits(M, (X, X))
    assert refines(M, wide) and not refines(wide, M)
    low, high = extremes(wide)
    assert not permits(M, low) and permits(M, high)


@pytest.mark.parametrize("field,value", [
    ("maximum", 11), ("minimum", 9), ("children", 3), ("deadline", 4),
    ("price", 6), ("key", 1), ("key", 2),
])
def test_widening_has_a_concrete_counterexample(field, value):
    wider = replace(M, **{field: value})
    assert not refines(wider, M)
    assert any(permits(wider, p) and not permits(M, p) for p in extremes(wider))


def test_nominal_cap_can_grow_without_new_discretion():
    a = replace(M, children=10)
    b = replace(a, children=100)
    assert refines(a, b) and refines(b, a)


def test_two_individually_valid_plans_do_not_compose():
    cap = replace(M, minimum=1)
    plan = (replace(X, units=6),)
    assert permits(cap, plan) and not permits(cap, plan + plan)


def test_lot_rounding_can_exceed_the_budget():
    cap = replace(M, minimum=1, maximum=9)
    assert not permits(cap, (replace(X, units=10),))


@pytest.mark.parametrize("change", [
    dict(minimum=0), dict(maximum=9), dict(price=0), dict(children=0),
    dict(deadline=-1), dict(children=True), dict(maximum=10.0),
])
def test_invalid_mandate(change):
    with pytest.raises(ValueError):
        replace(M, **change)


@pytest.mark.parametrize("change", [dict(price=0), dict(units=0), dict(tick=-1)])
def test_invalid_leg(change):
    with pytest.raises(ValueError):
        replace(X, **change)


def test_full_small_universe():
    plans, bits = audit()
    assert plans == 372 and len(bits) == 288 ** 2
    assert b"0" in bits and b"1" in bits
