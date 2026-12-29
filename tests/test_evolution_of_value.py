import json
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path

from research.parallax.evolution_of_value import panel as p


def test_price_signatures_and_history_controls():
    saved = Path(p.__file__).with_name("panel.json")
    result = p.run()
    assert json.loads(json.dumps(result)) == json.loads(saved.read_text())
    assert len(p.MIXES) == result["prices"]["classes"] == 84
    assert len(result["prices"]["free"]) == 8
    assert result["prices"]["free_ties"] == 6
    assert result["prices"]["priced_ties"] == 504
    assert len(result["prices"]["minimum"]) == 15
    assert all(len(k.split()) == 2 for k in result["prices"]["minimum"])
    states = result["histories"]["terminal"]
    assert states["G"]["free"] == states["O"]["free"] == "D"
    assert result["histories"]["classes"] == 4
    assert {order for s in states.values() for order in s["orders"]} == {
        "".join(o) for o in permutations(p.AXES)}
    for axis, state in states.items():
        fixed = tuple(sum(row)+2*row[p.AXES.index(axis)] for row in p.ROWS)
        assert fixed == state["scores"]


def test_exhaustive_swaps():
    for mix in p.MIXES:
        values = p.scores(mix)
        for i, j in p.PAIRS:
            left, right = values[i], values[j]
            tape = p.sweep(left, right)
            assert len(tape) == 49 and tape.count("=") == 1
            assert tape.index("=")-24 == left-right
            assert tape[::-1].translate(str.maketrans("LR", "RL")) == p.sweep(right, left)


def test_continuity_hidden_link():
    rows = p.continuity()
    assert len(rows) == 16
    assert rows["pb"]["P"]["regret"] == "1/8"
    assert rows["pb"]["C"]["regret"] == "3/16"
    assert rows["pbl"]["P"]["regret"] == "0"
    assert rows["pbl"]["C"]["regret"] == "1/16"
    for motive in "PC":
        assert rows["pblr"][motive]["errors"] == 0
        for mask, narrow in rows.items():
            for larger, wide in rows.items():
                if mask == "none" or (larger != "none" and set(mask) <= set(larger)):
                    assert Fraction(wide[motive]["regret"]) <= Fraction(narrow[motive]["regret"])
    for w in product((0, 1), repeat=4):
        actions = [p.decision(w, range(4), m) for m in "PC"]
        assert (actions[0] != actions[1]) == all(w)
    assert p.contrast() == {"failed": 0, "successful": 1}


def test_novelty_counts_capabilities_not_buttons():
    assert p.features(3, (6, 6, 6, 6)) == (0, 2, 1, 1)
    assert p.features(3, (6, 8, 9, 6)) == p.ROWS[3]
    assert p.features(2, (3, 5, 10, 15)) == (0, 0, 4, 0)
