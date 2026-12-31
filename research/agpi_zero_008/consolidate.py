"""Fixed-profile decision experiment. Only answer() observes the live profile."""
from itertools import combinations

WORDS = [tuple(map(int, f"{w:04b}")) for w in range(16)]
ALL = (1 << 16)-1
COLS = (0,) + tuple(sum(w[i] << j for j,w in enumerate(WORDS)) for i in range(4))
ALIGN = tuple(COLS[i] ^ COLS[j] for i,j in combinations(range(5),2))


def capture(word):
    """Persistent 007 summary and one temporary Boolean."""
    a,b,c,d = word
    return (2*(a ^ b ^ c) + d, a == b == 0)


def consolidate(summary, broad):
    """Scope only. There is no access to a word or to the eventual goal."""
    old, flag = summary
    return 4+(old % 2) if broad and flag else old


def groups(encode):
    cells = {}
    for i, w in enumerate(WORDS):
        tag = encode(w)
        cells[tag] = cells.get(tag, 0) | (1 << i)
    return tuple(cells[t] for t in sorted(cells))


def programs(cell):
    """Each allowed program is a constant or a read followed by optional flip."""
    out = {}
    for i, column in enumerate(COLS):
        for flip in (0,1):
            out.setdefault((column ^ (ALL*flip)) & cell, (i,flip))
    return out


def plan(cell, goal):
    """Return None when no legal read can meet the entire cell's obligations."""
    return programs(cell).get(goal & cell)


def answer(program, read):
    index, invert = program
    return (read(index) if index else 0) ^ invert
