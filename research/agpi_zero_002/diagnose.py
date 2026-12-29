"""AGPI-Zero 002. Counterfactual decisions on frozen exports. Standard library."""
import csv
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIGEST = "fdd504e613016bd1897108ea282718c6e4b3d115e32adcc81b9e04c98ab9aa76"
PAIRS = tuple(product(range(8), repeat=2))
TRIPLES = tuple(product(range(8), repeat=3))


def corpus():
    raw = (HERE / "frozen.csv").read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("changed corpus")
    for s, kind, n, t in csv.reader(raw.decode().splitlines()[1:]):
        if len(t) != 32 or set(t) - set("01"):
            raise ValueError("malformed decisions")
        yield f"{s}/{kind}/{n}", t


def flip(t, k):
    return t[:k] + ("1" if t[k] == "0" else "0") + t[k+1:]


def trace(t, a, b):
    v = h = 0
    path = []
    for i in range(4):
        pair = 2*((a >> i) & 1) + ((b >> i) & 1)
        k = 4*h + pair
        path.append(k)
        bit = int(t[k])
        h = 2*pair + bit
        v |= bit << i
    return v, tuple(path)


@lru_cache(maxsize=1024)
def failed(t):
    """Only the table's predictions enter the two families of equations."""
    f = [trace(t, a, b)[0] % 8 for a, b in PAIRS]
    bad = {8*a+b for a, b in PAIRS if f[8*a+b] != f[8*b+a]}
    bad.update(64+64*a+8*b+c for a, b, c in TRIPLES
               if f[8*f[8*a+b]+c] != f[8*a+f[8*b+c]])
    return frozenset(bad)


def propose(t):
    before = failed(t)
    trials = [(len(loss), k, loss) for k in range(32)
              if len(loss := failed(flip(t, k))) < len(before)]
    def select(options):
        return min(options)[1] if options else None
    return select(trials), select([p for p in trials if p[2] <= before])


def select_probe(t, certified):
    # max retains the first maximizer. PAIRS is lexicographic.
    return max(PAIRS, key=lambda p: len(set(trace(t, *p)[1]) - certified))


def diagnose(t, ask):
    """The callback returns one Boolean. No local or whole answer is read."""
    certified = set()
    history = []
    for _ in range(128):
        if len(certified) == 32:
            break
        a, b = select_probe(t, certified)
        v, path = trace(t, a, b)
        if set(path) <= certified:
            raise ValueError("stalled before certification")
        for i, k in enumerate(path):
            answer = ask(a, b, i+1, v % (2**(i+1)))
            if type(answer) is not bool:
                raise ValueError("missing verdict")
            if not answer:
                if k in certified:
                    raise ValueError("conflicting verdict")
                t = flip(t, k)
            certified.add(k)
            if not answer or i == 3:
                history.append((a, b, i+1, None if answer else k))
                break
    if len(certified) != 32:
        raise ValueError("round cap")
    return t, history
