"""Synthesize a transducer by elimination. No lengths in the controller."""

from itertools import product


def controllers():
    # State is just which tapes still contain a click.
    # Every move consumes a nonempty subset of available heads.
    states = ((True, False), (False, True), (True, True))
    choices = [
        [
            (pop_a, pop_b, emit)
            for pop_a, pop_b, emit in product((False, True), repeat=3)
            if (pop_a or pop_b) and (a or not pop_a) and (b or not pop_b)
        ]
        for a, b in states
    ]
    return [dict(zip(states, moves, strict=True)) for moves in product(*choices)]


def play(table, a, b):
    out = ""
    while a or b:
        left, right, emit = table[bool(a), bool(b)]
        if left:
            a = a[1:]
        if right:
            b = b[1:]
        if emit:
            out += "•"
    return out


def survivors(observations):
    pool = controllers()
    for a, b, target in observations:
        pool = [t for t in pool if play(t, a, b) == target]
        yield pool
