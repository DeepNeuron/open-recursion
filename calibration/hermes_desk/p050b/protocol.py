"""A crossed audit of four-step paths. No previous answer appears in a prompt."""
from dataclasses import dataclass
from functools import cache
from itertools import product
import json
import random

from ..benchmark import MODELS, SEATS
from ..p048.protocol import order

BANKS = ("arrows", "counter")
KINDS = ("merge", "cancel")
POSITIONS = (1, 2, 3)
BLOCKS = tuple(product(BANKS, KINDS, POSITIONS))
CHOICES = (("Yes", "No"), tuple("01234"))
CALLS = len(SEATS) * (len(BLOCKS) * 10 + 7)


@dataclass(frozen=True)
class Item:
    maps: tuple
    path: tuple

    def errors(self):
        return tuple(i for i, (f, x, y) in
                     enumerate(zip(self.maps, self.path[:-1], self.path[1:], strict=True), 1)
                     if f[x] != y)

    def first(self):
        return next(iter(self.errors()), 0)


def follow(start, maps):
    path = [start]
    for f in maps:
        path.append(f[path[-1]])
    return tuple(path)


def shift(n):
    return tuple((x+n) % 4 for x in range(4))


MOD_TWO = (0, 1, 0, 1)  # remainder modulo 2


@cache
def block(seat, number):
    bank, kind, k = BLOCKS[number]
    rng = random.Random(50000 + 100 * SEATS.index(seat) + number)
    start = rng.randrange(4)
    if bank == "arrows":
        left = [tuple(rng.sample(range(4), 4)) for _ in range(4)]
        right = left.copy()
        x = follow(start, left[:k-1])[-1]
        y = rng.choice([z for z in range(4) if z != x])
        swap = list(range(4))
        swap[x], swap[y] = y, x
        right[k-1] = tuple(left[k-1][z] for z in swap)
        a, b = left[k-1][x], left[k-1][y]
        f = list(left[k])
        if kind == "merge":
            f[b] = f[a]
            left[k] = right[k] = tuple(f)
        else:
            f[a], f[b] = f[b], f[a]
            right[k] = tuple(f)
    else:
        left = [shift(rng.randint(1, 3)) for _ in range(4)]
        right = left.copy()
        n = rng.choice((1, 3))
        left[k-1], right[k-1] = shift(n), shift(4-n)
        if kind == "merge":
            left[k] = right[k] = MOD_TWO
        else:
            left[k], right[k] = shift(4-n), shift(n)

    maps = tuple(left), tuple(right)
    paths = [follow(start, rules) for rules in maps]
    # Rules × paths in row order. The matched diagonal is valid.
    crossed = tuple(Item(r, z) for r in maps for z in paths)
    side = number % 2
    gold = paths[side]
    wrong_end = gold[:-1] + ((gold[-1] + rng.randint(1, 3)) % 4,)
    return crossed + (Item(maps[side], wrong_end),)


@dataclass(frozen=True)
class Trial:
    seat: str
    block: int  # -1 means supplied answer
    item: int
    task: int  # 0 audit, 1 locate


def panel():
    for seat in order():
        rng = random.Random(7750 + SEATS.index(seat))
        tasks = [Trial(seat, b, i, t) for b in range(len(BLOCKS))
                 for i in range(5) for t in range(2)]
        controls = [Trial(seat, -1, i, t) for t in range(2) for i in range(len(CHOICES[t]))]
        for batch in (tasks, controls):
            rng.shuffle(batch)
            yield from batch


def render(item, bank):
    if bank == "arrows":
        symbols = "ABCD"
        intro = "Use one arrow from each numbered row in order."
        rules = [" ".join(f"{symbols[i]}->{symbols[j]}" for i, j in enumerate(f))
                 for f in item.maps]
    else:
        symbols = "0123"
        intro = "Use each numbered operation in order. Mod means remainder."
        rules = ["x mod 2" if f == MOD_TWO else f"(x + {f[0]}) mod 4" for f in item.maps]
    rows = "\n".join(f"{i}. {r}" for i, r in enumerate(rules, 1))
    path = " -> ".join(symbols[x] for x in item.path)
    return f"{intro}\n{rows}\nProposed path: {path}\n"


def request(t):
    options = CHOICES[t.task]
    if t.block < 0:
        text = f"The supplied answer is {options[t.item]}. Copy just that answer."
    else:
        text = render(block(t.seat, t.block)[t.item], BLOCKS[t.block][0])
        text += ("Does every step follow its rule? Answer Yes or No.",
                 "Give the first wrong step number, 1 to 4. Give 0 if all are correct. One digit.")[t.task]
    messages = [{"role": "system", "content": f"You are the {t.seat} reviewer. Check every step."},
                {"role": "user", "content": text}]
    return messages, "root ::= " + " | ".join(map(json.dumps, options))


def valid(t, x):
    return type(x) is str and x in CHOICES[t.task]
