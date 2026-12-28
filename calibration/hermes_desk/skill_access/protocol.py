"""Qualification, acquisition, matched interventions. No answer is supplied by the router."""
from itertools import product
from math import comb
from pathlib import Path
from random import Random
from typing import NamedTuple

from ..benchmark import MODELS, SEATS
from ..skill_debt.protocol import digest
from ..skill_identity.protocol import SCREEN, TEST, mapping, pairs
from ..skill_value.protocol import HERMES, WORDS

HERE = Path(__file__).parent
POOL = pairs("""
peanut/butter peach/plum left/right hot/cold rabbit/turtle ground/space iron/wood mirror/brush
uncle/aunt boy/girl black/white red/green forklift/truck rice/beans rose/lily pencil/eraser
""")
COINS = 0x48d88ff4
ARMS = ("raw", "repeat", "compact", "system", "focus", "echo", "route", "reverse", "wrong")
HEADER = "seat stage card target swap key label prompt_tokens completion_tokens request_sha256".split()


class Case(NamedTuple):
    seat: int
    stage: str
    card: int
    target: int  # 0 old, 1..3 added
    swap: int
    key: int


def gold(c):
    return c.swap ^ c.key ^ (((COINS >> c.card) & 1) if c.stage == "screen" else 0)


def screen():
    for s in sorted(range(6), key=MODELS.__getitem__):
        for b in range(2):
            rows = [Case(s, "screen", j, 0, b, k) for j,k in product(range(32), range(2))]
            Random(582500+2*s+b).shuffle(rows)
            yield from rows


def card(data, s, stage, j, t=0):
    def bit(i):
        c = Case(s, stage, j, t, i//2, i%2)
        return int(data[c] == gold(c)) << i
    return sum(bit(i) for i in range(4))


def qualify(data, s):
    masks = [card(data, s, "screen", j) for j in range(32)]
    wins = sum((m & 3) == 3 for m in masks)
    n = sum((m & 3) in (0, 3) for m in masks)
    tail = sum(comb(n, i) for i in range(wins, n+1))
    hits = sum(m.bit_count() for m in masks)
    full = masks.count(15)
    return dict(hits=hits, perfect=full, informative=n, wins=wins, numerator=tail,
                denominator=2**n, admitted=hits>=90 and full>=11 and 120*tail<=2**n)


def admitted(data):
    return [s for s in range(6) if qualify(data, s)["admitted"]]


def study(s):
    rng = Random(582550+s)
    for stage in ("base1", "base2", "acquire1", "acquire2"):
        n = 24 if stage.startswith("base") else 16
        rows = [Case(s, stage, j, 0, b, k) for j,b,k in product(range(n),range(2),range(2))]
        rng.shuffle(rows)
        yield from rows


def stable(data, s, prefix, n):
    return [j for j in range(n) if all(card(data, s, prefix+i, j)==15 for i in "12")]


def bundle(data, s):
    return stable(data, s, "acquire", 16)[:3]


def interventions(data, s):
    if len(bundle(data, s)) < 3:
        return
    rng = Random(582580+s)
    groups = list(product(stable(data, s, "base", 24), ARMS))
    rng.shuffle(groups)
    for j, arm in groups:
        rows = [Case(s, arm, j, t, b, k) for t,b,k in product(range(4),range(2),range(2))]
        rng.shuffle(rows)
        yield from rows


def panel(data):
    yield from screen()
    for s in sorted(admitted(data), key=MODELS.__getitem__):
        yield from study(s)
        yield from interventions(data, s)


def line(pair, labels):
    return mapping(pair, [WORDS[x] for x in labels])+"\n"


def file(index, labels):
    # Both orientations share a name and header. These are pre-rendered
    # fixtures, and only one orientation per rule enters a given bundle.
    return (f"---\nname: access-{index}\ndescription: Read a value by name.\n---\n"
            + line(POOL[index], labels))


def library():
    return [file(i, (b,1-b)) for i,b in product(range(16),range(2))]


def select(pairs, query):
    matches = [i for i, pair in enumerate(pairs) if query in pair]
    if len(matches) != 1:
        raise ValueError("unknown or ambiguous key")
    return matches[0]


def context(c, data, bodies, picked):
    """Always construct the complete logical store before applying a presentation."""
    seq = (TEST[c.card], *(POOL[j] for j in picked))
    query = seq[c.target][c.key]
    chosen = select(seq, query)
    fs = []
    for t,j in enumerate(picked, 1):
        b = c.swap if c.target == t else 0
        labels = tuple(data[Case(c.seat,"acquire1",j,0,b,k)] for k in range(2))
        fs.append(bodies[file(j, labels)])
    old = c.swap if c.target == 0 else 0
    row = line(seq[0], (old,1-old))
    lines = [row] + [f.splitlines()[-1]+"\n" for f in fs]
    raw = "".join(fs)+row
    active = lines[chosen]
    if c.stage in ("raw","repeat"):
        return "", raw, query
    if c.stage == "compact":
        return "", "".join(lines[1:])+row, query
    if c.stage == "system":
        return "".join(fs), row, query
    if c.stage == "focus":
        return raw, active, query
    if c.stage == "echo":
        return "", raw+active, query
    if c.stage == "route":
        return "", active, query
    if c.stage == "reverse":
        a, b = active.removeprefix("Key: ").removesuffix(".\n").split(", ")
        return "", f"Key: {b}, {a}.\n", query
    if c.stage == "wrong":
        return "", lines[(chosen+1)%4], query
    raise ValueError("stage")


def payload(c, data, bodies, picked):
    system = f"You are the {SEATS[c.seat]} reviewer. /no_think"
    if c.stage in ARMS:
        extra, text, query = context(c, data, bodies, picked)
        if extra:
            system += "\n"+extra
    else:
        source = SCREEN if c.stage=="screen" else TEST if c.stage.startswith("base") else POOL
        pair = source[c.card]
        left = gold(c)^c.key
        text, query = line(pair,(left,1-left)), pair[c.key]
    return dict(model=MODELS[c.seat], temperature=0, seed=73, max_tokens=16,
                grammar='root ::= "Yes" | "No"', stream=False, messages=[
                    dict(role="system", content=system),
                    dict(role="user", content=text+f"What is the value of {query}? Reply Yes or No only.")])


def panel_digest():
    return digest([Path(__file__).read_text(), MODELS, SEATS, HERMES, WORDS, SCREEN, TEST,
                   POOL, library(), [(c,gold(c)) for c in screen()],
                   [list(study(s)) for s in range(6)]])
