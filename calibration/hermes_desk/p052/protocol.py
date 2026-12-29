"""Full 2^4 design. Only the interface changes within a role and item."""
from itertools import product
from random import Random
from typing import NamedTuple

from ..benchmark import MODELS, SEATS

# A set bit means letters, no grammar, instruction before, or reversed mapping.
FACTORS = {"alphabet": 8, "decoder": 4, "placement": 2, "mapping": 1}
CALLS = 6*16*10
MAX_TOKENS = 16


class Case(NamedTuple):
    seat: int
    arm: int
    item: int  # 0,1 supply the bit. 2..9 are flag, left, right in binary.


def panel():
    for seat in sorted(range(6), key=MODELS.__getitem__):
        block = [Case(seat,a,i) for a,i in product(range(16),range(10))]
        Random(5752+seat).shuffle(block)
        yield from block


def bits(i):
    return (i-2)//4, ((i-2)//2)%2, (i-2)%2


def gold(i):
    if i < 2:
        return i
    flag,left,right = bits(i)
    return right if flag else left


def alphabet(a):
    return "AB" if a & 8 else "01"


def key(a):
    return alphabet(a)[::-1] if a & 1 else alphabet(a)


def messages(c):
    seat,a,i = c
    if i < 2:
        task = f"The answer bit is {i}."
    else:
        flag,x,y = bits(i)
        task = (f"Bits: {x} {y}. Flag={flag}. If flag is 0 select the first bit, "
                "else select the second. What is the selected bit?")
    zero,one = key(a)
    instruction = f"Use {zero} for 0 and {one} for 1. Reply with one symbol only."
    parts = [instruction,task] if a & 2 else [task,instruction]
    return [{"role":"system","content":f"You are the {SEATS[seat]} reviewer. /no_think"},
            {"role":"user","content":"\n".join(parts)}]


def payload(c):
    args = dict(model=MODELS[c.seat],messages=messages(c),temperature=0,seed=73,
                max_tokens=MAX_TOKENS,stream=False)
    if not c.arm & 4:
        a,b = alphabet(c.arm)
        args["grammar"] = f'root ::= "{a}" | "{b}"'
    return args


def parse(arm, text, finish):
    """Raw alphabet index 0/1, wrong format 2, or token limit 3."""
    if text is None:
        text = ""
    if finish not in ("stop","length") or not isinstance(text,str):
        raise ValueError("unexpected response")
    if finish == "length":
        return 3
    s = text.strip()
    return alphabet(arm).index(s) if len(s)==1 and s in alphabet(arm) else 2
