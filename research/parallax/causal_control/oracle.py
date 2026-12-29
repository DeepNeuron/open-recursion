"""Truth tables via cube edges. Policy pairs via explicit two-state transitions."""
from collections import Counter
from itertools import product
import json
import sys


def decisive(table, n):
    # Test one direction of every undirected edge. No parity computation.
    for axis in range(n):
        bit = 1 << axis
        for word in range(1 << n):
            if not word & bit and table[word] == table[word | bit]:
                return False
    return True


def play(world, moves):
    state = world
    for move in moves:
        if move:
            state = 1 - state
    return state


def pair(signal, plans):
    return tuple(play(world, plans[signal[world]]) for world in (0, 1))


def replay(emit=None):
    tables = {}
    policies = Counter()
    for n in range(5):
        hits = 0
        width = 1 << n
        for code in range(1 << width):
            table = [(code >> i) & 1 for i in range(width)]
            ok = decisive(table, n)
            hits += ok
            if emit:
                emit(f"T,{n},{code},{int(ok)}")
        tables[str(n)] = {"total": 1 << width, "decisive": hits}
    for n in range(1, 7):
        words = list(product((0, 1), repeat=n))
        for a, b in product((0, 1), repeat=2):
            for i, j in product(range(len(words)), repeat=2):
                u, v = pair((a, b), (words[i], words[j]))
                kind = str(u) if u == v else "-"
                policies[kind] += 1
                if emit:
                    emit(f"P,{n},{a},{b},{i},{j},{u},{v},{kind}")
    return {"tables": tables, "policies": dict(policies)}


if __name__ == "__main__":
    if sys.argv[1:] == ["rows"]:
        replay(print)
    else:
        print(json.dumps(replay(), indent=2, sort_keys=True))
