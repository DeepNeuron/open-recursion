from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path

import pytest

from research.parallax.math014 import audit
from research.parallax.math014.collective import _expected4, select


def test_registration():
    path = Path(audit.__file__).with_name('panel.json')
    assert audit.audit() == json.loads(path.read_text())


def test_empty():
    assert select({}, [], 1) == ((), (), 0, 0)


def test_reassembly_beats_existing_lists():
    # All-but-first on six vertices. Every original column scores 5/30.
    menu = {i: set(range(6)) - {i} for i in range(6)}
    atoms = [(i, i, j, Q(1, 30)) for i in menu for j in menu[i]]
    top, fixed, mass, success = select(menu, atoms, 5)
    assert len(top) == 5 and len(fixed) == 3
    assert mass == Q(5, 6) and success == Q(3, 10) > Q(1, 6)


def test_conditioning_against_complete_coin_enumeration():
    edges = {(0, 1): 2, (1, 3): 7, (2, 0): 5, (3, 2): 11}
    for state in product(range(3), repeat=4):
        kept = {i for i, s in enumerate(state) if s == 1}
        free = {i for i, s in enumerate(state) if s == 2}
        outcomes = [kept | {j for j, bit in zip(sorted(free), bits) if bit}
                    for bits in product(range(2), repeat=len(free))]
        score = sum(w for b in outcomes for (i, j), w in edges.items()
                    if i not in b and j in b)
        assert _expected4(edges, kept, free)*len(outcomes) == 4*score


def test_mixed_origins_within_one_menu_entry():
    menu = {'a': (1, 3), 'b': (1, 2)}
    atoms = [('a', 0, 1, Q(1, 7)), ('b', 3, 1, Q(2, 7)),
             ('a', 2, 3, Q(3, 7)), ('b', 0, 2, Q(1, 7))]
    top, picked, mass, score = select(menu, atoms, 2)
    assert top == (1, 3) and mass == Q(6, 7)
    assert score == sum(w for _, i, j, w in atoms if i not in picked and j in picked)
    assert 4*score >= mass


def test_invalid_witness():
    for atom in [('a', 1, 1, 1), ('a', 0, 2, 1), ('b', 2, 1, 1),
                 ('a', 0, 1, -1), ('a', 0, 1, 0.25)]:
        with pytest.raises(ValueError):
            select({'a': [1]}, [atom], 1)
    with pytest.raises(ValueError):
        select({'a': [1, 2]}, [], 1)


def test_tail_greedy_against_permutations():
    from itertools import permutations
    from research.parallax.math014.coverage import greedy_tail

    # Independent oracle via complete raw label paths. Includes linear masks.
    masks = [frozenset(s) for s in audit.subsets(5, 5) if s]
    for profile in (lambda i: 1, lambda i: (i*i+1) % 7, lambda i: int(i % 3 == 0)):
        weights = {s: profile(i) for i, s in enumerate(masks)}
        paths = []
        for s, w in weights.items():
            orders = list(permutations(s))
            paths.extend((a[0], set(a[1:]), Q(w, len(orders))) for a in orders)

        def observe(t):
            return sum(w for i, tail, w in paths if tail & (set(t)-{i}))

        for k in range(1, 7):
            target, fixed, covered, won = greedy_tail(weights, k)
            optimum = max(observe(t) for t in audit.subsets(5, k))
            actual = sum(w for i, tail, w in paths if i not in fixed and tail.intersection(fixed))
            assert len(target) <= k and set(fixed) <= set(target)
            assert covered == observe(target)
            assert covered >= (1-Q(k-1, k)**k)*optimum
            assert actual >= won >= covered/4
    assert greedy_tail({frozenset({0}): 1}, 1) == ((), (), 0, 0)
    with pytest.raises(ValueError):
        greedy_tail({frozenset(): 1}, 1)
