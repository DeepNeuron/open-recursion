"""Direct synthesis, witness replay and an independent determinant oracle."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product

import pytest

from calibration.experimental_reality.designs import (
    BEST,
    SWITCHES,
    boundary_record,
    enumerate_designs,
    triple_margin,
)
from calibration.experimental_reality.experiment import Budget, assess, collision


def verify(u, y, fit, real, b):
    """Rebuild each used reading without any fitting or rank routines."""
    assert fit is not None
    assert len(fit.modes) <= (b.real if real else b.fake)
    assert len(fit.omitted) <= (b.real_bad if real else b.fake_bad)
    for t, (p, v, w) in enumerate(zip(u, y, fit.weights, strict=True)):
        if t in fit.omitted:
            assert w is None
            continue
        if real:
            assert w[0]
        cols = (p, *fit.modes) if real else fit.modes
        assert len(w) == len(cols)
        assert all(
            z == sum(c[i] * a for c, a in zip(cols, w, strict=True))
            for i, z in enumerate(v)
        )


def test_exact_calibration():
    # Independently inject signs, cancellation, drifting amplitudes and
    # one arbitrarily replaced whole observation, on both sides.
    for mode, fail in product(product((-1, 0, 1), repeat=3), range(-1, 5)):
        for physical in (False, True):
            obs = []
            for t, p in enumerate(BEST):
                x = (1, -2, 3, -1, 2)[t] if physical else 0
                w = (-1, 2, 0, -2, 3)[t]
                row = tuple(x * q + w * r for q, r in zip(p, mode, strict=True))
                obs.append((9, 11, -5) if t == fail else row)
            result = assess(BEST, obs)
            assert result.verdict == ("physical only" if physical else "artifact only")
            verify(
                BEST,
                obs,
                result.physical if physical else result.artifact,
                physical,
                Budget(),
            )


def det(triple):
    (x, y, z), (p, q, r), (a, b, c) = triple
    return x * q * c + y * r * a + z * p * b - z * q * a - y * p * c - x * r * b


def test_binary_minimum_with_repetitions():
    candidates = list(product((0, 1), repeat=3))[1:]
    for settings in combinations_with_replacement(candidates, 5):
        assert any(not det(t) for t in combinations(settings, 3))
        report = collision(settings)
        assert report is not None
        result = assess(settings, report)
        assert result.verdict == "ambiguous"
        verify(settings, report, result.artifact, False, Budget())
        verify(settings, report, result.physical, True, Budget())
    assert all(
        any(det(t) for t in combinations(group, 3))
        for group in combinations(SWITCHES, 4)
    )
    assert collision(SWITCHES) is None


def test_all_signed_designs():
    candidates = [
        p for p in product((-1, 0, 1), repeat=3) if next((x for x in p if x), 0) > 0
    ]
    result = Counter()
    for settings in combinations(candidates, 5):
        separated = all(det(t) for t in combinations(settings, 3))
        assert (collision(settings) is None) == separated
        result[separated] += 1
    assert result == {True: 132, False: 1155}
    assert enumerate_designs() == {0: 1155, Fraction(1, 9): 120, Fraction(1, 7): 12}
    assert min(triple_margin(t) for t in combinations(BEST, 3)) == Fraction(1, 7)


def test_sharp_boundary():
    # An independent plane normal witnesses the obstructing triple.
    w = (2, 4, -1)
    assert sum(map(abs, w)) == 7
    for t in (0, 2, 4):
        assert abs(sum(x * y for x, y in zip(BEST[t], w, strict=True))) == 1
    for radius in (1, 2, 17):
        real, fake, record = boundary_record(radius)
        assert [i for i in range(5) if real[i] != record[i]] == [1]
        assert [i for i in range(5) if fake[i] != record[i]] == [3]
        for t, (p, v) in enumerate(zip(BEST, record, strict=True)):
            for i, obs in enumerate(v):
                if t != 1:
                    clean = (
                        14 * radius * p[i]
                        - radius * (2, 0, 12, 0, 16)[t] * (1, 0, 2)[i]
                    )
                    assert abs(clean - obs) <= radius
                if t != 3:
                    clean = radius * (2, 0, -2, 0, -12)[t] * (0, 1, 4)[i]
                    assert abs(clean - obs) <= radius


def test_unrestricted_echo_and_misspecification():
    # An unrestricted source-free echo is misclassified if the mode cap
    # is asserted without warrant. High rank alone does not justify acceptance.
    assert assess(BEST, BEST).verdict == "physical only"
    assert assess(BEST, BEST, Budget(fake=3)).verdict == "ambiguous"
    alien = ((1, 0, 0), (1, 0, 0), (0, 1, 0), (0, 1, 0), (0, 0, 1))
    assert assess(BEST, alien).verdict == "outside model"
    # Repeating the same intervention with a changing source is inconclusive.
    same = ((1, 2, 3),) * 100
    assert assess(same, same).verdict == "ambiguous"


def test_adaptive_twins():
    # Recompute the next prompt from actual prior observations in each world.
    def run(rule, source, seed):
        seen = []
        for t in range(10):
            query = tuple(
                (seed + i + sum(sum(row) for row in seen)) % 5 - 2 for i in range(3)
            )
            physical = query if source else (0, 0, 0)
            seen.append(rule(query, physical, t))
        return seen

    def echo(q, _, t):
        return q

    def clean(q, x, t):
        return x

    for seed in range(16):
        assert run(echo, False, seed) == run(clean, True, seed)


def test_exact_fit_corner_cases():
    for u in [BEST, BEST[:4]]:
        y = tuple(tuple(Fraction(n, 3) for n in row) for row in u)
        b = Budget(0, 0, 0, 0)
        result = assess(u, y, b)
        assert result.verdict == "physical only"
        verify(u, y, result.physical, True, b)
    # One independent nonparallel constraint requires avoiding two lines.
    out = assess(((1, 0),), ((0, 1),), Budget(1, 0, 0, 0))
    assert out.verdict == "physical only"
    verify(((1, 0),), ((0, 1),), out.physical, True, Budget(1, 0, 0, 0))
    # Two different settings cannot both be cancelled by one fixed mode.
    assert (
        assess(BEST[:2], ((0, 0, 0),) * 2, Budget(1, 0, 0, 0)).verdict
        == "artifact only"
    )


def test_frontier_grid():
    for r, s, d, q in product(range(3), range(3), range(2), range(2)):
        for m, n in [
            (r + s + 1, r + s + d + q + 1),
            (r + s, r + s + d + q + 1),
            (r + s + 1, r + s + d + q),
        ]:
            if not m or not n:
                continue
            settings = [tuple(t**i for i in range(m)) for t in range(n)]
            assert (collision(settings, Budget(r, s, d, q)) is None) == (
                m > r + s and n > r + s + d + q
            )


def test_reject_malformed():
    for data in ([], [[]], [(1, 2), (3,)], [(0, 0)]):
        with pytest.raises(ValueError):
            assess(data, data)
    for x in (None, False, 0.0):
        with pytest.raises(TypeError):
            assess([(1,)], [(x,)])
    with pytest.raises(ValueError):
        assess(BEST, BEST, Budget(real=2))
    with pytest.raises(ValueError):
        Budget(fake_bad=-1)
