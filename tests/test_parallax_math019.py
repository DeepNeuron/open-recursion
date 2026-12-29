"""Cross-check the measurement model without using the Fano column scorer."""
import importlib.util
import json
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]/'research/parallax/math019'
SPEC = importlib.util.spec_from_file_location('math019_audit', ROOT/'audit.py')
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)


def test_frozen_panel():
    assert audit.run() == json.loads((ROOT/'panel.json').read_text())


def test_joint_defects_are_hidden_from_pairs():
    a, b = audit.designs()
    for k in (1, 2):
        for sites in combinations(range(7), k):
            for assignment in product((0, 1), repeat=k):
                def count(rows):
                    return sum(tuple(x >> i & 1 for i in sites) == assignment for x in rows)
                assert count(a) == count(b)
    assert a.count(0) == 136 and b.count(0) == 0
    assert sum(x.bit_count() for x in a) == sum(x.bit_count() for x in b)


def test_reduced_matrices_directly():
    # Small selector with paired controls. Compare every reduced matrix
    # by tracing computational amplitudes vs the diagonal Walsh-mask rule.
    # Two different labels (0000 and 1111 in the tag) force distance >=4.
    masks = [0b000001, 0b111110]
    state = {}
    for x in range(256):
        u = (x & 3).bit_count()%2
        state[x] = (-1)**((masks[u] & (x >> 2)).bit_count())
    for i, j in combinations(range(8), 2):
        a, b = 1 << i, 1 << j
        offsets = (0, a, b, a | b)
        rest = [x for x in state if not (x & (a | b))]
        for z, w in product(offsets, repeat=2):
            direct = sum(state[x | z]*state[x | w] for x in rest)
            spectral = sum((-1)**(((m << 2 | t) & (z ^ w)).bit_count())
                           for m in masks for t in (0, 3))
            assert direct == 16*spectral


def test_pair_sum_can_overcount():
    # One character breaks both candidate pairs at once.
    assert sum((5 & pair).bit_count()%2 for pair in (3, 12)) == 2
    assert 5 not in {0, 3, 12, 15}


def test_matching_failure_without_gap():
    # For a single logical product all labels co-occur.
    _, xx, _ = audit.spectral(3, 4, audit.Q(1, 3))
    assert xx < 1
    assert all((-1)**((15 & pair).bit_count()) == 1 for pair in (3, 5, 9))


def test_no_strict_descent_in_design_b():
    # Post-panel attack. For retention > 1/2, two sites in one block
    # must agree more often than half the time. Condition on the payload.
    # The 34 selector sites come from 17 independent duplicated fair bits.
    # A tag bit is fair conditional on (u,o), and tags are jointly uniform.
    _, rows = audit.designs()
    assert len({(r, r ^ u) for r in range(256) for u in range(256)}) == 256**2
    # Within data, the >1/2 graph splits into the two template sides.
    sides = [sum((3 << (4*i)) for i in range(7))]
    sides.append(((1 << 28)-1) ^ sides[0])
    words = [audit.payload(m, o) for m in rows for o in (0, 1)]
    for i, j in combinations(range(28), 2):
        agree = sum(((w >> i) ^ (w >> j)) & 1 == 0 for w in words)
        same_side = (i % 4 < 2) == (j % 4 < 2)
        assert (2*agree > len(words)) == same_side
    # A single minority site can never be placed in a constant block of size >=2.
    feasible = [w for w in words if all((w & side).bit_count() not in (1, 13)
                                       for side in sides)]
    assert len(feasible) == 36 < len(words)//2
    # At most this many free selector components remain, for every width >=3.
    for r in range(3, 81):
        assert 80 * 2**(34//r) < (80//r) * 2**17
