"""Two constructions over anonymous word / output traces. No meter imports."""
from itertools import product

LETTERS = "ABC"


def validate(records):
    if not records:
        raise ValueError("empty evidence")
    for word, bits in records.items():
        if (not word or len(word) != len(bits)
                or set(word) - set(LETTERS) or set(bits) - set("01")):
            raise ValueError("malformed trace")


def run(machine, word):
    state = 0
    bits = []
    for ch in word:
        bit, state = machine[state][LETTERS.index(ch)]
        bits.append(str(bit))
    return "".join(bits)


def fits(records, size):
    """Enumerate complete tables. Each cell gives (emission, destination)."""
    validate(records)
    if size not in (1, 2):
        raise ValueError("outside registered budget")
    alphabet = list(product(range(2), range(size)))
    rows = list(product(alphabet, repeat=len(LETTERS)))
    return {m for m in product(rows, repeat=size)
            if all(run(m, w) == s for w, s in records.items())}


def split(machines):
    """Find an observable disagreement, ignoring purely hidden differences."""
    for length in range(1, 5):  # a pair of two-state machines has <=4 joint states
        for letters in product(LETTERS, repeat=length):
            word = "".join(letters)
            replies = sorted({run(m, word) for m in machines})
            if len(replies) > 1:
                return dict(word=word, replies=replies)
    return None


def quotient(records):
    """Induce state names from complete one-command response signatures.

    This constructs a candidate. Coinciding immediate answers alone cannot
    justify merging histories on unrestricted systems.
    """
    validate(records)
    edges = {}
    for word, bits in records.items():
        for i, char in enumerate(word):
            ports = edges.setdefault(word[:i], {})
            if ports.setdefault(char, int(bits[i])) != int(bits[i]):
                raise ValueError("conflicting replies from reset")
    signatures = {h: tuple(row[x] for x in LETTERS) for h, row in edges.items()
                  if set(row) == set(LETTERS)}
    if "" not in signatures:
        raise ValueError("unobserved initial signature")
    order = list(dict.fromkeys(signatures[h] for h in sorted(signatures, key=lambda h: (len(h), h))))
    ids = {h: order.index(s) for h, s in signatures.items()}
    machine = []
    for state, signature in enumerate(order):
        row = []
        for letter, bit in zip(LETTERS, signature, strict=True):
            targets = {ids[h+letter] for h in ids if ids[h] == state and h+letter in ids}
            if len(targets) != 1:
                raise ValueError("unknown or incompatible successor")
            row.append((bit, targets.pop()))
        machine.append(tuple(row))
    machine = tuple(machine)
    if any(run(machine, w) != s for w, s in records.items()):
        raise ValueError("inconsistent quotient")
    return machine, ids


def majority(records):
    validate(records)
    counts = {x: [0, 0] for x in LETTERS}
    for word, bits in records.items():
        for x, bit in zip(word, bits, strict=True):
            counts[x][int(bit)] += 1
    return (tuple((int(one > zero), 0) for zero, one in counts.values()),)


def learn(left, right):
    if left.keys() & right.keys():
        raise ValueError("expected disjoint panels")
    pool = {**left, **right}
    groups = {"left": left, "right": right, "pooled": pool}
    versions = {k: [fits(data, i) for i in (1, 2)] for k, data in groups.items()}
    common = versions["left"][1] & versions["right"][1]
    candidate, names = quotient(pool)
    if common != versions["pooled"][1] or common != {candidate}:
        raise ValueError("joint identification failed")
    return dict(machine=candidate, signatures=names, baseline=majority(pool),
                counts={k: list(map(len, pair)) for k, pair in versions.items()},
                private_splits={k: split(versions[k][1]) for k in ("left", "right")})
