"""Infer robust supports and both intact access sets. No priority input."""
from functools import lru_cache
from itertools import permutations

SITES = (1, 2, 4, 8)  # I J X Y
ORDERS = tuple(permutations(SITES))
LOW = {b: sum(1 << x for x in range(16) if not x & b) for b in SITES}
# Bit x denotes an input still consistent with intact values on the read sites.
CUBES = tuple(tuple(sum(1 << x for x in range(16) if not (x ^ goal) & seen)
                    for seen in range(16)) for goal in (0, 15))


def supports(table):
    """Every failing input must contradict at least one protected copy."""
    failures = tuple(x ^ goal for goal in (0, 15) for x in range(16)
                     if (table >> x & 1) != int(bool(goal)))
    result = []
    for k in range(16):
        if not any(s & k == s for s in result) and all(k & e for e in failures):
            result.append(k)
    return tuple(result)


def candidates(table):
    """All pairs of intact read masks compatible with the observed table."""
    change = {b: (table ^ (table >> b)) & LOW[b] for b in SITES}
    relevant = [[sum(b for b in SITES if not seen & b and change[b] & cube)
                 for seen, cube in enumerate(cubes)] for cubes in CUBES]
    possible = set()
    for order in ORDERS:
        zero = one = 0
        for b in order:
            zero |= b & relevant[0][zero]
            one |= b & relevant[1][one]
        possible.add(zero | (one << 4))
    return tuple(sorted(possible))


@lru_cache(maxsize=65536)
def plan(words):
    """Return minimax depth and the first optimal question at that depth."""
    if len(words) == 1:
        return 0, None
    if not words:
        raise ValueError("no compatible execution")
    best = (9, None)
    for q in range(8):
        yes = tuple(w for w in words if w & (1 << q))
        if not yes or len(yes) == len(words):
            continue
        no = tuple(w for w in words if not w & (1 << q))
        cost = 1 + max(plan(no)[0], plan(yes)[0])
        if cost < best[0]:
            best = cost, q
        if cost == (len(words) - 1).bit_length():
            break
    return best


def identify(words, delay):
    """Query only intact trials. Return the unique read sets and transcript."""
    log = []
    while len(words) > 1:
        _, q = plan(words)
        hit = delay(q // 4, q % 4)
        log.append((q, hit))
        words = tuple(w for w in words if bool(w & (1 << q)) == hit)
    if not words:
        raise ValueError("delay observations contradict the supplied model")
    return words[0], tuple(log)


def calibrate(action):
    table = sum(action(x) << x for x in range(16))
    if not (table & (1 << 15)) or table & 1:
        raise ValueError("controller fails intact recall")
    return supports(table), candidates(table)
