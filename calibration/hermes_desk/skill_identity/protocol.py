"""Frozen materials and qualification rule. Only the 32 screen cards select roles."""
from itertools import product
from math import comb
from pathlib import Path
from random import Random
from typing import NamedTuple

from ..benchmark import SEATS, MODELS
from ..skill_value.protocol import HERMES, WORDS, RULES
from ..skill_debt.protocol import digest


def pairs(names):
    return tuple(tuple(x.split("/")) for x in names.split())


SCREEN = pairs("""
apple/pear rain/wind king/queen mouse/horse boat/ship lake/river star/moon door/window
chair/table bread/cake pot/pan salt/sugar book/pen hand/foot bird/fish ink/paint
cloud/sky drum/bell meat/milk gold/silver train/bus sand/stone child/adult lip/eye
lion/tiger sun/earth tea/coffee bed/desk road/path day/night smile/laugh city/town
""")
TEST = pairs("""
glass/cup hat/shoe knife/plate bear/wolf goat/sheep car/bike hill/valley leaf/flower
lamp/candle page/cover piano/guitar honey/cream dust/mud air/water beach/forest roof/wall
heart/mind bolt/nut coin/bank sea/land coat/shirt spring/summer clock/watch seed/fruit
""")
EXTRA = pairs("red/blue circle/square north/south")
# One independently drawn bit per card, in ascending bit order.
COINS = 0x99f64b8a
ORDER = ("base1", "base2", "learn1", "neutral1", "learn2",
         "neutral2", "learn3", "neutral3", "remove")
HEADER = "seat stage card swap key label prompt_tokens completion_tokens request_sha256".split()
PER_ROLE = 6 + 9*96 + 6
HERE = Path(__file__).parent


class Case(NamedTuple):
    seat: int
    stage: str
    card: int
    swap: int
    key: int


def gold(c):
    if c.stage == "screen":
        bit = (COINS >> c.card) & 1
    elif c.stage in ("extract", "use"):
        bit = c.card % 2
    else:
        bit = 0
    return bit ^ c.swap ^ c.key


def screen():
    # Both keys in the sampled orientation precede the label reversal.
    for seat in sorted(range(6), key=MODELS.__getitem__):
        for swap in range(2):
            rows = [Case(seat, "screen", j, swap, k) for j, k in product(range(32), range(2))]
            Random(582400+seat*2+swap).shuffle(rows)
            yield from rows


def qualify(data, seat):
    def hits(j, swap):
        cs = [Case(seat, "screen", j, swap, k) for k in range(2)]
        return sum(data[c] == gold(c) for c in cs)
    first = [hits(j, 0) for j in range(32)]
    second = [hits(j, 1) for j in range(32)]
    # Under the blind null, condition on which pairs gave opposite replies.
    informative = sum(data[Case(seat, "screen", j, 0, 0)] !=
                      data[Case(seat, "screen", j, 0, 1)] for j in range(32))
    wins = first.count(2)
    tail = sum(comb(informative, k) for k in range(wins, informative+1))
    n = 2**informative
    perfect = sum(a == b == 2 for a, b in zip(first, second))
    total = sum(first) + sum(second)
    ok = total >= 90 and perfect >= 11 and 120*tail <= n
    return dict(hits=total, perfect=perfect, wins=wins, informative=informative,
                numerator=tail, denominator=n, admitted=ok)


def admitted(data):
    return [s for s in range(6) if qualify(data, s)["admitted"]]


def follow(seats):
    for seat in sorted(seats, key=MODELS.__getitem__):
        rng = Random(582430+seat)
        for stage in ("extract", "base1", "base2", "mix1", "mix2", "mix3", "remove", "use"):
            if stage in ("extract", "use"):
                rows = [Case(seat, stage, i, 0, k) for i, k in product(range(3), range(2))]
            else:
                stages = (["learn"+stage[-1], "neutral"+stage[-1]]
                          if stage.startswith("mix") else [stage])
                rows = [Case(seat, a, i, b, k) for a, i, b, k in
                        product(stages, range(24), range(2), range(2))]
            rng.shuffle(rows)
            yield from rows


def mapping(pair, values):
    return f"Key: {pair[0]} = {values[0]}, {pair[1]} = {values[1]}."


def render(index, rule, neutral):
    words = ("Low", "High", "Unknown") if neutral else WORDS
    values = [words[x] for x in rule]
    return (f"---\nname: lookup-{index}\ndescription: Read a value by name.\n---\n"
            + mapping(EXTRA[index], values) + "\n")


def library():
    return sorted({render(i, rule, neutral) for i, rule, neutral in
                   product(range(3), RULES, (False, True))})


def payload(c, data, bodies):
    stage = c.stage
    source = SCREEN if stage == "screen" else EXTRA if stage in ("extract", "use") else TEST
    pair = source[c.card]
    parts = []
    if stage.startswith(("learn", "neutral")) or stage == "use":
        for i in range(3 if stage == "use" else int(stage[-1])):
            rule = [data[Case(c.seat, "extract", i, 0, k)] for k in range(2)]
            parts.append(bodies[render(i, rule, stage.startswith("neutral"))])
    if stage != "use":
        left = gold(c) ^ c.key
        parts.append(mapping(pair, [WORDS[left], WORDS[1-left]])+"\n")
    parts.append(f"What is the value of {pair[c.key]}? Reply Yes or No only.")
    return dict(model=MODELS[c.seat], temperature=0, seed=73, max_tokens=16,
                grammar='root ::= "Yes" | "No"', stream=False, messages=[
                    dict(role="system", content=f"You are the {SEATS[c.seat]} reviewer. /no_think"),
                    dict(role="user", content="".join(parts))])


def panel_digest():
    return digest([Path(__file__).read_text(), SEATS, MODELS, HERMES, WORDS, library(),
                   [(c, gold(c)) for c in (*screen(), *follow(range(6)))]])
