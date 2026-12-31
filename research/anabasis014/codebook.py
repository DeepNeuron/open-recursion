"""Supplement after scoring. Encode by implications, without future tables."""
from . import keep


def signature(rows):
    """Order boundary and every labelled XOR consequence, in canonical order."""
    span = {(0, 0)}
    for x, bit in rows:
        span |= {(q ^ x, value ^ bit) for q, value in span}
    return keep.boundary(tuple(sorted(rows))), tuple(sorted(span))


def build():
    # Fixed public protocol for the three-slot panel. The decoder stores
    # one representative per key. We count archive-specific bits only.
    book = {}
    for rows in keep.panel():
        try:
            retained = keep.keep(rows)
        except ValueError:
            continue
        book.setdefault(signature(retained), retained)
    return book


def encode(rows, book):
    key = signature(keep.keep(rows))
    return bytes([tuple(book).index(key)])


def decode(code, book):
    if len(code) != 1 or code[0] >= len(book):
        raise ValueError("unknown archive code")
    return tuple(book.values())[code[0]]


def verify():
    # The scoring oracle is introduced only after the book is constructed.
    book = build()
    from . import score
    lookup, seen, used = {}, set(), set()
    for rows in keep.panel():
        full = score.support(3, rows)
        if not all(full):
            continue
        code = encode(rows, book)
        if score.support(3, decode(code, book)) != full:
            raise ValueError("lossy code")
        if lookup.setdefault(full, code) != code:
            raise ValueError("two codes for one profile")
        seen.add(score.unrestricted(rows))
        used.add(code)
    if len(lookup) != len(book) or len(used) != len(book):
        raise ValueError("unreachable entries")
    return len(book), len(seen)


if __name__ == "__main__":
    print("Promised and unrestricted class counts:", *verify())
