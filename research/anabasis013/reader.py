"""Truth-table synthesis over observable response words. No graph inputs."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import product


def singles(n):
    return tuple(1 << i for i in range(n))


def atoms(n):
    return frozenset({(0,)*(1 << n)} | {
        tuple(int(bool(x & bit)) for x in range(1 << n)) for bit in singles(n)})


def apply(table, f, g):
    return tuple(table[2*a+b] for a, b in zip(f, g, strict=True))


def compatible(words, evidence):
    return frozenset(w for w in words if all(w[x] == y for x, y in evidence))


def fits(n, evidence):
    old = atoms(n)
    out = defaultdict(set)
    for t in product((0, 1), repeat=4):
        for f, g in product(old, repeat=2):
            w = apply(t, f, g)
            if all(w[x] == y for x, y in evidence):
                out[t].add(w)
    return dict(out)


def probabilities(families, p):
    if not families or not isinstance(p, Fraction) or not 0 < p < 1:
        raise ValueError("need surviving tables and an interior rational prior")
    # During calibration each surviving table has the same two ordered
    # operand witnesses. Model mass counts each distinct table once.
    weights = {t: p if t[3] else 1-p for t in families}
    total = sum(weights.values())
    return {t: v/total for t, v in weights.items()}


def learn(n, evidence, ask):
    """Return old fits, table posteriors' supports and the queried mask."""
    old = compatible(atoms(n), evidence)
    if old:
        return old, {}, {}, None
    before = fits(n, evidence)
    if not before:
        raise ValueError("no binary repair")
    if len(before) == 1:
        return old, before, before, None
    for x in sorted(range(1 << n), key=lambda i: (i.bit_count(), i)):
        owners = [set(w[x] for w in ws) for ws in before.values()]
        if sum(map(len, owners)) == len(set.union(*owners)):
            answer = ask(x)
            after = fits(n, (*evidence, (x, answer)))
            if len(after) != 1:
                raise ValueError("inconsistent calibration")
            return old, before, after, x
    raise ValueError("no single test resolves the operation")


@lru_cache(None)
def language(n, table):
    """Least fixed point of pointwise application for the fitted table."""
    words = atoms(n)
    while True:
        more = words | {apply(table, f, g) for f, g in product(words, repeat=2)}
        if words == more:
            return words
        words = more


def contributors(n, word):
    return sum(bit for bit in singles(n) if word[bit] != word[0])


def revisit(n, table, archive, ask):
    words = compatible(language(n, table), archive)
    log = ()
    while True:
        if not words:
            raise ValueError("outside fitted language")
        yield log, words
        if len(words) == 1:
            return
        choices = []
        for x in singles(n):
            split = Counter(w[x] for w in words)
            if len(split) > 1:
                choices.append((max(split.values()), x))
        if not choices:
            raise ValueError("singleton tests insufficient")
        _, q = min(choices)
        log += ((q, ask(q)),)
        words = compatible(words, log[-1:])
