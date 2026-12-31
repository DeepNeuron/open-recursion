"""Alternative transition arithmetic, permutation semantics and attacks."""

from collections import Counter
from itertools import combinations, product
from math import comb

import pytest

from calibration.mathematical_necessity.discover import discover, words
from calibration.mathematical_necessity.experiment import challenge, heldout
from calibration.mathematical_necessity.fixture import flash
from calibration.mathematical_necessity.panels import adaptive, minimum, probes


def image(w, n=5):
    def send(x):
        for c in w:
            x = (x + 1 if c == "a" else -x) % n
        return x

    return tuple(map(send, range(n)))


def test_black_box_and_transfer():
    calls = []

    def read(w):
        calls.append(w)
        return flash(w)

    m = discover(read, 3)
    assert [s.classes for s in m.splits] == [2, 3, 5, 7, 8, 9]
    assert len(set(calls)) == len(calls) == 463
    assert max(map(len, calls)) == 10
    assert all(m.predict(w) == value for w, value in m.probes)
    assert heldout(m) == (129024, 129024)
    assert len(calls) == 463


def test_every_split_has_an_experimental_witness():
    contexts = [("", "")]
    for s in discover(flash, 3).splits:
        assert all(flash(l + s.u + r) == flash(l + s.v + r) for l, r in contexts)
        assert flash(s.before + s.u + s.after) != flash(s.before + s.v + s.after)
        contexts.append((s.before, s.after))


def test_independent_permutation_composition_and_associativity():
    m = discover(flash, 3)
    effects = list(map(image, m.representatives))
    assert len(set(effects)) == len(m.table) == 10
    for i, j in product(range(10), repeat=2):
        assert effects[m.table[i][j]] == tuple(effects[j][x] for x in effects[i])
        for k in range(10):
            assert m.table[m.table[i][j]][k] == m.table[i][m.table[j][k]]
    assert (
        sum(m.table[i][j] != m.table[j][i] for i, j in product(range(10), repeat=2))
        == 60
    )
    assert flash("aba") and not flash("aab")
    # Streaming from home can use five sites. Splicing needs the full effect.
    assert image("")[0] == image("b")[0]
    assert flash("aa") != flash("aba")


def test_probe_budget_by_direct_enumeration():
    m = discover(flash, 3)
    columns = probes(m)
    assert len(columns) == 25 and all(sum(c) == 2 for c in columns)
    # Independently pack detector answers into a bit mask per motion.
    for panel in combinations(columns, 5):
        assert len(set(zip(*panel))) < 10
    fixed, counts = minimum(m)
    assert counts[:-1] == [comb(25, k) for k in range(6)]
    assert len(fixed) == 6
    assert (
        len({tuple(flash(l + w + r) for l, r in fixed) for w in m.representatives})
        == 10
    )
    height, tree = adaptive(m)
    paths = []
    for i, w in enumerate(m.representatives):
        node = tree
        n = 0
        while isinstance(node, tuple):
            (l, r), no, yes = node
            node = yes if flash(l + w + r) else no
            n += 1
        assert node == i
        paths.append(n)
    assert max(paths) == height == 5


def counts(w, k):
    c = Counter({"": 1})
    for x in w:
        c.update({p + x: n for p, n in c.items() if len(p) < k})
    return c


@pytest.mark.parametrize("k", range(8))
def test_pattern_attack(k):
    u, v = challenge(k)
    assert counts(u, k) == counts(v, k)
    assert counts(u, k + 1) != counts(v, k + 1)
    assert flash(u) and not flash(v)


def test_renamed_controls_and_shuffled_enumeration():
    for order in ("xy", "yx"):

        def ask(w):
            return flash(w.translate(str.maketrans("xy", "ba")))

        m = discover(ask, 3, order)
        assert len(m.table) == 10
        assert all(m.predict(w) == ask(w) for w in words(order, 10))


def test_shallow_success_can_be_wrong():
    m = discover(flash, 1)
    assert len(m.table) == 2
    assert all(m.predict(w) == v for w, v in m.probes)
    assert m.predict("aba") != flash("aba")
    with pytest.raises(ValueError, match="cover"):
        discover(flash, 2)


def test_delayed_rival():
    def rival(w):
        return flash(w) != (len(w) > 10)

    learned = discover(rival, 3)
    assert learned == discover(flash, 3)
    assert all(learned.predict(w) != rival(w) for w in words("ab", 11) if len(w) == 11)


def test_controls_do_not_force_ten_or_noncommutativity():
    for n in (3, 4, 5, 6):

        def instrument(w, n=n):
            return image(w, n)[0] == 0

        m = discover(instrument, 4)
        assert len(m.table) == 2 * n
        assert all(m.predict(w) == instrument(w) for w in words("ab", 9))
    m = discover(lambda w: (w.count("a") + 2 * w.count("b")) % 5 == 0, 3)
    assert len(m.table) == 5
    assert all(m.table[i][j] == m.table[j][i] for i, j in product(range(5), repeat=2))
    assert len(discover(lambda w: False, 3).table) == 1


def test_explorer_uses_exported_operation_and_witnesses():
    import json
    from pathlib import Path

    page = (
        Path(__file__).parents[1] / "calibration/mathematical_necessity/explorer.html"
    ).read_text()
    payload = json.loads(page.split("const data=")[1].splitlines()[0])
    m = discover(flash, 3)
    expected = {
        "table": m.table,
        "reps": m.representatives,
        "light": m.light,
        "atoms": m.atoms,
        "panel": minimum(m)[0],
        "tree": adaptive(m)[1],
    }
    assert payload == json.loads(json.dumps(expected))
