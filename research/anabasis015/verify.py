"""Replay a fixed strategy with tuple-valued response functions."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

HERE = Path(__file__).parent
WORLDS = tuple(product((0, 1), repeat=6))
ALL_WORDS = frozenset((0,) + tail for tail in product((0, 1), repeat=7))


def panel():
    for line in (HERE/"proposals.txt").read_text().splitlines():
        def unpack(token):
            bits = f"{int(token, 16):014b}"[::-1]
            return tuple((i//2+1, i % 2) for i, b in enumerate(bits) if b == "1")
        full, keep = map(unpack, line.split())
        if not set(keep) < set(full) or len(dict(full)) != len(full):
            raise ValueError("expected a real deletion from a consistent archive")
        yield full, keep


def frozen():
    data = (HERE/"frozen.json").read_bytes()
    if sha256(data).hexdigest() != "86c03c0fc5b93645480ff58b0b2c2b04637eb82a9cdffc231b93cb1722985c40":
        raise ValueError("policy changed")
    return json.loads(data)


@lru_cache(None)
def close(tables):
    words = {(0,)*8}
    for bit in (1, 2, 4):
        words.add(tuple(int(bool(bit & x)) for x in range(8)))
    while True:
        start = len(words)
        for t in tables:
            table = (0,) + t
            previous = tuple(words)
            for a in previous:
                for b in previous:
                    words.add(tuple(table[2*x+y] for x, y in zip(a, b, strict=True)))
                if len(words) == 128:
                    return frozenset(words)
        if start == len(words):
            return frozenset(words)


def language(w):
    return close(tuple(sorted({w[:3], w[3:]})))


def fit(f, rows):
    return all(f[x] == y for x, y in rows)


def parse(encoded):
    stream = iter(encoded)

    def visit():
        c = next(stream)
        if c in "YN":
            return c == "Y"
        return int(c), visit(), visit()
    tree = visit()
    if next(stream, None) is not None:
        raise ValueError("unused branch")
    return tree


def play(tree, w):
    log = {}
    while type(tree) is tuple:
        q, low, high = tree
        if q in log or q not in range(6):
            raise ValueError("invalid audit")
        log[q] = w[q]
        tree = high if w[q] else low
    return tree, log


def index(w):
    return sum(b << i for i, b in enumerate(w))


def cost(labels, recipe):
    tree = parse(recipe["tree"])
    fixed = next(qs for k in range(7) for qs in combinations(range(6), k)
                 if all(any(a[q] != b[q] for q in qs)
                        for a in WORLDS for b in WORLDS if labels[a] != labels[b]))
    counts = Counter()
    depths = Counter()
    for w in WORLDS:
        verdict, log = play(tree, w)
        live = [v for v in WORLDS if all(v[q] == b for q, b in log.items())]
        if {labels[v] for v in live} != {verdict}:
            raise ValueError("leaf authorizes an incompatible decision")
        depths[len(log)] += 1
        counts["queries"] += len(log)
        counts["early"] += len(live) > 1
        counts["authorized"] += verdict
        counts["early_yes"] += verdict and len(live) > 1
        counts["yes_multiple_languages"] += verdict and len({language(v) for v in live}) > 1
    if (max(depths), counts["queries"]) != (recipe["depth"], recipe["total"]):
        raise ValueError("cost mismatch")
    return dict(fixed=len(fixed), depths=dict(depths), **counts)


def run():
    packet = frozen()
    counts, profiles = Counter(), {}
    pairs = {w: language(w) for w in WORLDS}
    union_xor = (1, 1, 1, 1, 1, 0)
    if pairs[union_xor] != ALL_WORDS:
        raise ValueError("incomplete expansion")
    for (full, kept), key in zip(panel(), packet["keys"], strict=True):
        survivors = {f for f in ALL_WORDS if fit(f, kept)}
        lost = {f for f in survivors if not fit(f, full)}
        if not lost:
            raise ValueError("expansion failed to expose deletion")
        safe = {w: not words.intersection(lost) for w, words in pairs.items()}
        if sum(1 << index(w) for w in WORLDS if safe[w]) != int(key, 16):
            raise ValueError("decision profile mismatch")
        if key not in profiles:
            profiles[key] = dict(archives=0, **cost(safe, packet["policies"][key]))
        profile = profiles[key]
        profile["archives"] += 1
        for item in ("queries", "early", "authorized", "early_yes", "yes_multiple_languages"):
            counts[item] += profile[item]
        counts["archives"] += 1
        for w in WORLDS:
            separate = safe[w[:3]*2] and safe[w[3:]*2]
            counts["cases"] += 1
            counts["separate_yes"] += separate
            counts["separate_false_yes"] += separate and not safe[w]
            counts["empty_equal"] += safe[w] and not survivors.intersection(pairs[w])
            if w == union_xor:
                counts["union_xor_exposed"] += separate and not safe[w]
    return dict(counts=dict(counts), profiles=profiles, languages=len(set(pairs.values())))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
