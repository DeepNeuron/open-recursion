"""Deterministic replay. Only the discovery phase queries the training oracle."""

from itertools import product

from .discover import discover
from .fixture import flash
from .panels import adaptive, minimum


def challenge(depth):
    u, v = "b", "ab"
    for _ in range(depth):
        u, v = u + v + "b", v + u + "b"
    tail = next("a" * i for i in range(5) if flash(u + "a" * i))
    return u + tail, v + tail


def heldout(model):
    correct = total = 0
    for n in range(11, 17):
        for w in product("ab", repeat=n):
            word = "".join(w)
            correct += model.predict(word) == flash(word)
            total += 1
    return correct, total


def run():
    m = discover(flash, 3)
    for s in m.splits:
        print(s)
    print("Queries", len(m.probes), "longest", max(len(w) for w, _ in m.probes))
    print("Representatives", m.representatives)
    for row in m.table:
        print(*row)
    print("Fixed", minimum(m))
    print("Adaptive", adaptive(m))
    print("Transfer", heldout(m))
    for k in range(1, 7):
        u, v = challenge(k)
        print(k, len(u), m.predict(u), m.predict(v))


if __name__ == "__main__":
    run()
