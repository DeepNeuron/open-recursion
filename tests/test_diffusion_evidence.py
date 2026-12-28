"""Controls for the registered Boolean menu. No external calls."""
from itertools import combinations
import json
from pathlib import Path

from research.parallax.diffusion_evidence import oracle as o


def test_registered_gap_and_subsets():
    menu = (3, 1, 4)
    assert o.costs(menu) == (3, 2, 1, 1)
    for pair in combinations(menu, 2):
        assert o.fixed(pair, o.EXACT) is None
    assert o.costs((3, 3, 3)) == (None, None, 1, 1)
    assert o.costs((0, 15, 0)) == (None,) * 4


def test_zero_information_and_existing_tie():
    for method in (o.fixed, o.adaptive):
        assert method((), (1, 1, 1, 1)) == 0
        assert method((), o.EXACT) is None


def test_grid():
    counts = json.loads(Path(o.__file__).with_name("counts.json").read_text())
    assert counts == o.summary()
    assert all(sum(row.values()) == 4096 for row in counts["costs"].values())
    for menu, (f, a, t, u) in o.grid():
        assert (f is None) == (a is None)
        assert (t is None) == (u is None)
        if f is not None:
            assert 2 <= a <= f <= 3
            assert t is not None and t <= f and u <= a
        if t is not None:
            assert 1 <= u <= t <= 3
        # Simultaneous inversion of test labels and reordering preserves cost.
        assert o.costs(tuple(q ^ 15 for q in reversed(menu))) == (f, a, t, u)


def test_threshold_is_not_inferred_from_number_of_signatures():
    assert o.costs((3, 0, 0)) == (None, None, 1, 1)
    assert o.costs((5, 0, 0)) == (None,) * 4


def test_exhaustive_noise_and_dependence_controls():
    """Exploratory. Enumerate decoders directly, including conflicting supports."""
    from itertools import product

    for bits, expected in ((1, 2), (2, 50)):
        alphabet = list(product((0, 1), repeat=bits))
        supports = [set(s) for n in range(1, len(alphabet) + 1)
                    for s in combinations(alphabet, n)]
        decoders = [dict(zip(alphabet, outputs))
                    for outputs in product((0, 1), repeat=len(alphabet))]
        solvable = 0
        for left, right in product(supports, repeat=2):
            possible = any(all(f[x] == 0 for x in left) and
                           all(f[y] == 1 for y in right) for f in decoders)
            assert possible == left.isdisjoint(right)
            solvable += possible
        assert solvable == expected
