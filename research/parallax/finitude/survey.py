"""Active control: the integer line and a ring with matching short answers."""

from itertools import combinations, product

from .infer import Claim, audit


def stage(ask, depth):
    """Only a depth budget and an equality callback. No state labels or size."""
    words = ["".join(w) for n in range(depth + 1) for w in product("ab", repeat=n)]
    panel = tuple(Claim(u, v, ask(u, v)) for u, v in combinations(words, 2))
    result = audit("ab", {"ideal": panel})
    return tuple(c.same for c in panel), result


def endpoint(word):
    x = 0
    for move in word:
        x = -x if move == "a" else 1 - x
    return x


def replay():
    for depth in range(7):
        line, l = stage(lambda u, v: endpoint(u) == endpoint(v), depth)
        ring, r = stage(lambda u, v: (endpoint(u) - endpoint(v)) % 6 == 0, depth)
        expected = ("undetermined", None) if depth < 6 else ("finite", 6)
        if ((line == ring) != (depth < 6) or l.verdict != "undetermined"
                or (r.verdict, r.upper) != expected):
            raise AssertionError((depth, l, r))
        print(depth, len(line), line == ring, l.verdict, r.verdict, r.upper)


if __name__ == "__main__":
    replay()
