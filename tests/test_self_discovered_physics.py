"""Independent checks on the synthesis, split, and limits of the cave."""

from fractions import Fraction as Q
from itertools import chain, product
from math import asin, atan, isclose, prod, sin, tan

import pytest

from calibration.self_discovered_physics.cave import (
    distance,
    refraction,
    tape,
    transfer_grid,
    transmit,
    trials,
)
from calibration.self_discovered_physics.discover import Rule, infer, replay, reuse
from calibration.self_discovered_physics.words import controllers, play, survivors


def test_unary_observer():
    rows, hold = distance(tape)
    trace = list(survivors(rows))
    assert len(controllers()) == 24
    assert list(map(len, trace)) == [12, 2, 2, 2, 2, 1, 1, 1, 1, 1]
    (table,) = trace[-1]
    assert all(play(table, a, b) == y for a, b, y in hold)
    assert list(survivors([rows[1], rows[6]]))[-1] == [table]
    for i, j in product(range(21), repeat=2):
        assert play(table, "a" * i, "b" * j) == "•" * abs(i - j)


def test_same_readings_different_paths():
    # A fork and a line can give identical home tapes.
    a, b = "•", "•••"
    line, fork = "••", "••••"
    assert list(survivors([(a, b, line), (a, b, fork)]))[-1] == []
    assert infer([(1, 3, 2), (1, 3, 4)], 4)[0] is None


def modular_rank(rows, d):
    """Different feature enumeration and finite-field elimination.
    A nonzero minor here is nonzero over the rationals."""
    p = 1000003
    exponents = [
        e
        for e in product(range(d + 1), repeat=len(rows[0]))
        if sum(e) <= d and e[-1] <= 2
    ]
    matrix = []
    for row in rows:
        residues = [x.numerator * pow(x.denominator, -1, p) % p for x in row]
        matrix.append(
            [
                prod(a**i for a, i in zip(residues, e, strict=True)) % p
                for e in exponents
            ]
        )
    rank = 0
    while matrix:
        pivot = matrix.pop()
        if not any(pivot):
            continue
        rank += 1
        j = next(i for i, a in enumerate(pivot) if a)
        matrix = [
            [(x * pivot[j] - y * v[j]) % p for x, y in zip(v, pivot, strict=True)]
            for v in matrix
        ]
    return rank, len(exponents)


@pytest.mark.parametrize(
    "index,degree,rank,size",
    [(0, 2, 9, 71), (1, 2, 9, 88), (2, 2, 14, 494), (3, 4, 11, 48)],
)
def test_identification(index, degree, rank, size):
    _, _, (rows, hold) = trials()[index]
    assert len({r[:-1] for r in rows + hold}) == len(rows) + size
    assert len(hold) == size
    steps = replay(rows)
    law = steps[-1].after
    assert steps[-1].nullity == 1 and law.degree == degree
    assert all(law.predict(row[:-1]) == row[-1] for row in rows + hold)
    assert modular_rank(rows[:rank], degree) == (rank, rank + 1)
    assert steps[rank - 1].nullity == 1 and steps[rank - 1].after == law
    assert infer(rows, degree - 1) == (None, 0)
    assert infer(rows[::-1], degree) == (law, 1)
    for i, (r, step) in enumerate(zip(rows, steps, strict=True)):
        if i and step.before == r[-1]:
            assert step.after == steps[i - 1].after
    # One off-by-one read can destroy every fit in the claimed class.
    broken = [*rows[:-1], (*rows[-1][:-1], rows[-1][-1] + 1)]
    assert infer(broken, degree) == (None, 0)


def test_transfer_changes_the_required_degree():
    rows, _ = distance()
    chart, _ = infer(rows, 2)
    raw = transfer_grid()
    assert len(raw) == 125
    assert modular_rank(raw, 3) == (34, 34)
    assert modular_rank(raw, 4) == (64, 65)
    direct, dim = infer(raw, 4)
    assert dim == 1 and direct.degree == 4
    assert direct.predict((10, 3, 3)) == Q(7, 3)
    options = dict(reuse(raw, chart, 2))
    assert options[(0, 2)] == options[(1, 2)] == (None, 0)
    law, dim = options[(0, 1)]
    assert dim == 1 and law.predict((7, 3)) == Q(7, 3)
    assert law.predict((0, 0)) is None


def test_outward_and_equal_height_shortcuts_break():
    ds, _, mirrors, bends = trials()
    for case, n in [(ds, 5), (mirrors, 3), (bends, 2)]:
        rows, _ = case[-1]
        guess = replay(rows[:n])[-1].after
        assert guess.predict(rows[n][:-1]) != rows[n][-1]
    # A new physical setup with identical first-order gain, different bending.
    assert Q(5, 3) * 3 == Q(2) * Q(5, 2)
    first, _ = infer(bends[-1][0], 4)
    second, _ = infer(refraction(Q(2), Q(5, 2))[0], 4)
    assert first != second
    assert first.predict((Q(8, 17),)) == Q(24, 257)
    assert transmit(Q(4), Q(1, 2), 3) is None


def test_independent_angular_replay():
    _, _, mirror, bend = trials()
    for b, h, k, p in chain(*mirror[-1]):
        assert isclose(atan(p / h), atan((b - p) / k))
    for x, y in chain(*bend[-1]):
        assert isclose(tan(asin(0.6 * sin(atan(x / 3)))), y, abs_tol=1e-12)


def test_ambiguous_and_irrational_roots_withheld():
    # Order 1, x, y, xx, xy, yy
    for coeff in [(2, 0, -3, 0, 0, 1), (-2, 0, 0, 0, 0, 1), (1, 0, 0, 0, 0, 1)]:
        assert Rule(2, coeff, 2).predict((0,)) is None


def test_frozen_explanations_and_sequential_guesses():
    # The early rules shown in the explorer are actual prefix fits.
    for (_, _, (rows, held)), n, hits, guess in zip(
        trials(),
        (5, 3, 3, 2),
        (38, 10, 60, 0),
        (None, 5, Q(3, 2), Q(340, 1799)),
        strict=True,
    ):
        trace = replay(rows)
        early = trace[n - 1].after
        assert trace[n].before == guess
        assert sum(early.predict(r[:-1]) == r[-1] for r in held) == hits
        assert trace == [replay(rows[:i])[-1] for i in range(1, len(rows) + 1)]
