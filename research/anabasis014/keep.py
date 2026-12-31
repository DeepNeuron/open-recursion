"""Encoder. Input is an archive only. No response tables or query identifiers."""
from hashlib import sha256
from itertools import product
import json


def below(x, y):
    return x & y == x


def boundary(rows):
    return tuple((x, bit) for x, bit in rows if not any(
        x != y and bit == value and (below(y, x) if bit else below(x, y))
        for y, value in rows))


def extend(rows, seed=()):
    """Add independent rows. A conflicting dependency is outside the promise."""
    kept = list(seed)
    span = {0: 0}
    for x, bit in (*seed, *rows):
        if x in span:
            if span[x] != bit:
                raise ValueError("no parity extension")
            continue
        if (x, bit) not in seed:
            kept.append((x, bit))
        span.update({x ^ y: bit ^ value for y, value in span.items()})
    return tuple(sorted(kept))


def keep(archive):
    rows = tuple(sorted(archive))
    if any(x <= 0 or bit not in (0, 1) for x, bit in rows):
        raise ValueError("expected positive masks with binary responses")
    if len(dict(rows)) != len(rows):
        raise ValueError("repeated mask")
    if any(a > b and below(x, y) for x, a in rows for y, b in rows):
        raise ValueError("no monotone extension")
    return extend(rows, boundary(rows))


def panel():
    for state in product((None, 0, 1), repeat=7):
        yield tuple((x, y) for x, y in enumerate(state, 1) if y is not None)


def commitment():
    digest = sha256()
    for rows in panel():
        try:
            chosen = keep(rows)
        except ValueError:
            chosen = None
        digest.update((json.dumps([rows, chosen], separators=(',', ':')) + '\n').encode())
    return digest.hexdigest()


if __name__ == "__main__":
    print(commitment())
