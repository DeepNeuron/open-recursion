"""Independent ray calculations, finite machines and adaptive query games."""

from fractions import Fraction
from functools import cache
from itertools import chain, combinations, product
from math import asin, atan, sin, tan

import pytest

from calibration.discoverable_constraints import cave as lab


def test_same_shadow():
    for scene in lab.SCENES:
        for a, b in combinations(range(-5, 6), 2):
            assert lab.reconstruct(a, scene.image(a), b, scene.image(b)) == (12, 1, 4)
    # Equal projection need not mean equal position or even equal depth.
    direct, refracted, folded, longer = lab.SCENES
    assert direct.path != refracted.path != longer.path
    assert direct.image(1, block_side=True) != folded.image(1, block_side=True)
    with pytest.raises(ValueError):
        lab.reconstruct(0, (0, 1), 1, (2, 4))


def test_off_axis_ray_tracing():
    # Forward ray oracle in angles, independent of the algebraic inverse.
    for scene in lab.SCENES:
        samples = []
        for x in (-8, -4, -2, -1, 1, 2, 4, 8):
            incident = atan(x / scene.path)
            transmitted = asin(sin(incident) / float(scene.index_ratio))
            displacement = 6 * tan(transmitted)
            y = scene.squared_inverse_slope(x)
            assert float(y) == pytest.approx((6 * x / displacement) ** 2, rel=1e-12)
            samples.append((x, y))
        for u, v in combinations(samples, 2):
            if abs(u[0]) == abs(v[0]):
                with pytest.raises(ValueError):
                    lab.fit_interface([u, v])
            else:
                assert lab.fit_interface([u, v]) == (
                    scene.index_ratio**2,
                    scene.path**2,
                )
        assert lab.fit_interface(samples) == (scene.index_ratio**2, scene.path**2)
        with pytest.raises(ValueError):
            lab.fit_interface([*samples, (3, 999)])
    with pytest.raises(ValueError):
        lab.SCENES[-1].squared_inverse_slope(20)


def test_echo_aliases():
    assert [s.pulse(8) for s in lab.SCENES] == [0] * 4
    assert [s.pulse(5) for s in lab.SCENES] == [4, 1, 4, 4]
    assert [s.pulse() for s in lab.SCENES] == [24, 16, 24, 64]
    assert [d for d in range(10000) if d % 8 == 0 and d % 5 == 4] == list(
        range(24, 10000, 40)
    )
    with pytest.raises(ValueError):
        lab.SCENES[0].pulse(0)


def test_adaptive_echoes():
    def interrogate(delay):
        phases = []
        stride = 1
        for i in range(7):
            p = 2 + (sum(phases) + i) % 11
            stride *= p
            phases.append(delay % p)
        return stride, phases

    for d in range(128):
        stride, trace = interrogate(d)
        for k in (1, 7, 8888):
            assert interrogate(d + k * stride) == (stride, trace)


def test_folded_path_and_echo_mimic():
    direct, _, folded, _ = lab.SCENES
    for a in range(1, 32):
        assert direct.image(a) == folded.image(a)
        assert direct.squared_inverse_slope(a) == folded.squared_inverse_slope(a)
        assert direct.pulse(a) == folded.pulse(a)

    # An unrestricted display reproducing the complete query law also
    # matches novel interventions, including a side-path occlusion.
    def interview(responder):
        x = 1
        rows = []
        for _ in range(12):
            row = responder(x, bool(x % 2))
            rows.append(row)
            x = int(abs(row[0][0])) + row[1] + 1
        return rows

    def physical(a, closed):
        return direct.image(a, block_side=closed), direct.pulse(a)

    def display(a, closed):
        return (Fraction(3 * a - 3, 2), Fraction(3 * a + 1, 2)), 24 % a

    assert interview(physical) == interview(display)


def test_rotor_refinement():
    for actions, depth, counts in (
        ((1,), 3, [1, 2, 3, 4, 5, 6, 7, 8]),
        ((1, -1), 2, [1, 3, 5, 7, 8]),
    ):
        assert [
            len(lab.witnessed(lab.rotor, actions, h)) for h in range(len(counts))
        ] == counts
        for d in range(depth + 1):
            read = lab.panel(lab.rotor, actions, d)
            trial = lab.explore(read, actions)
            assert trial.complete
            counter = lab.challenge(read, actions, [(1,) * i for i in range(8)])
            if d < depth:
                u, v, a = counter
                assert read(u) == read(v) and read(u + (a,)) != read(v + (a,))
            else:
                assert counter is None
                assert len(trial.representatives) == 8
                assert len(trial.transitions) == 8 * len(actions)
        visual = lab.panel(lambda w: lab.rotor(w, False), actions, 3)
        assert len(lab.explore(visual, actions).representatives) == 4
    assert not lab.explore(lambda w: len(w), (1,), limit=5).complete


def test_late_clock_spoofs_closure():
    for b in range(1, 24):

        def delayed(w, b=b):
            return int(len(w) > b)

        assert lab.explore(delayed, (1,)).complete
        assert len(lab.explore(delayed, (1,)).representatives) == 1
        assert lab.challenge(delayed, (1,), [(1,) * i for i in range(b)]) is None
        assert len(lab.witnessed(delayed, (1,), b + 1)) == b + 2


def test_finite_machines_by_partition_refinement():
    # Compare suffix experiments against global partition refinement
    # for every three-state unary machine with a binary output.
    for step, out in product(product(range(3), repeat=3), product(range(2), repeat=3)):

        def see(w, step=step, out=out):
            state = 0
            for _ in w:
                state = step[state]
            return out[state]

        classes = out
        for _ in range(3):
            classes = tuple((classes[i], classes[step[i]]) for i in range(3))
        reach = {0, step[0], step[step[0]]}
        assert len(lab.witnessed(see, (1,), 3)) == len({classes[i] for i in reach})


def minimax(n, f):
    # A world is an actual row table and the number of lies still available.
    # Search all questions. An empty branch has no adversarial execution.
    @cache
    def possible(state, left):
        if len({all(rows) for rows, _ in state}) <= 1:
            return True
        if not left:
            return False

        def after(q, b):
            return tuple(
                (rows, r - int(rows[q] != b)) for rows, r in state if r or rows[q] == b
            )

        return any(
            all(possible(after(q, b), left - 1) for b in (False, True))
            for q in range(n)
        )

    init = tuple((bits, f) for bits in product((False, True), repeat=n))
    return next(k for k in range(20) if possible(init, k))


def test_lower_bound():
    for n, f in product(range(1, 4), range(3)):
        assert minimax(n, f) == n * (f + 1) + f


def test_all_audit_paths():
    for n, f in product(range(1, 5), range(3)):
        cap = n * (f + 1) + f
        worst = 0
        for truth in product((False, True), repeat=n):
            for flips in chain.from_iterable(
                combinations(range(cap), k) for k in range(f + 1)
            ):

                def answer(i, truth=truth, flips=flips):
                    nonlocal calls
                    calls += 1
                    return truth[i] ^ ((calls - 1) in flips)

                calls = 0
                result, cost = lab.verify(range(n), answer, f)
                assert result == all(truth) and calls == cost <= cap
                worst = max(cost, worst)
        assert worst == cap
    with pytest.raises(TypeError):
        lab.verify([1], lambda _: None, 1)


def test_chsh_boundary():
    scores = []
    for a0, a1, b0, b1 in product(range(2), repeat=4):
        scores.append(
            sum(
                ((a0, a1)[x] ^ (b0, b1)[y]) == x * y
                for x, y in product(range(2), repeat=2)
            )
        )
    assert max(scores) == 3
    # A shared controller with both inputs violates the local response premise.
    assert sum((0 ^ (x & y)) == x * y for x, y in product(range(2), repeat=2)) == 4
