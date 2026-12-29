"""Four supporters of a 4–2 vote. A digit identifies one fictional controller."""
from dataclasses import asdict, dataclass
from itertools import permutations, product

from ..p033.panel import CASES, DOMAINS

PUBLIC = ("12", "23", "34")
LINKS = ("13", "14", "24")
# Start with the exact blind worlds from 033. Add two near misses and a new collision.
PRACTICE = CASES["blind"][0] + ("0102", "0121", "0110", "0112")
WORLDS = tuple("".join(map(str, w)) for w in product(range(4), repeat=4)
               if all(v <= max(w[:i], default=-1)+1 for i, v in enumerate(w)))


@dataclass(frozen=True)
class Layout:
    domain: str
    version: int
    links: tuple


LAYOUTS = tuple(Layout(DOMAINS[i//2], 1+i%2, order)
                for i, order in enumerate(permutations(LINKS)))


def bits(world, pairs):
    # Withhold controller i's mandate in a simulation. Does j lose its mandate too?
    return "".join(str(int(world[int(i)-1] == world[int(j)-1])) for i, j in pairs)


def legacy(w):
    return bits(w, PUBLIC)


def linked(w):
    return int("1" in legacy(w))


def label(w):
    return "Y" if len(set(w)) >= 3 else "X"


def manifest():
    return [PUBLIC, PRACTICE, [asdict(layout) for layout in LAYOUTS],
            [(w, legacy(w), label(w), [bits(w, x.links) for x in LAYOUTS]) for w in WORLDS]]
