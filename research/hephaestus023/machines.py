"""Fixed training-free control ensemble and reproducible design lock."""
import json
from random import Random

from .design import invent


ROWS = ((9, 3, 3, 1), (4, 4, 4, 4), (1, 3, 3, 9))
COLORS = tuple(i//3 for i in range(9)) + (0, 1, 2)


def machine(seed):
    rng = Random(seed)
    buttons = {}
    for letter in "AB":
        targets = [list(range(3*i, 3*i+3)) for i in range(3)]
        for pool in targets:
            rng.shuffle(pool)
        move = []
        for _ in range(3):
            labels = [0, 1, 2]
            rng.shuffle(labels)
            move.extend(targets[label].pop() for label in labels)
        buttons[letter] = tuple(move + [9, 10, 11])
    return buttons


def freeze():
    plans = []
    for seed in range(32):
        controls = machine(seed)
        result = invent(COLORS, controls, ROWS)
        dual = result.pop("decoder")
        assert all(value.denominator == 1 for row in dual for value in row)
        plans.append(dict(seed=seed, **result))
    return dict(decoder=[[int(x) for x in row] for row in dual], plans=plans)


if __name__ == "__main__":
    print(json.dumps(freeze(), sort_keys=True, indent=2))
