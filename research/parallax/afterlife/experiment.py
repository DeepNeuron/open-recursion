"""Enumerate the old observations, future properties and anonymous lessons."""
from itertools import combinations, product
import json
import sys

BITS = (0, 1)
PAIRS = tuple(combinations(range(4), 2))
WORLDS = tuple(product(BITS, repeat=4))
READINGS = tuple(product(BITS, repeat=2))


def demos(p):
    # p is the answer on equal readings. The second example is a contrast.
    return {(0, 0): p, (0, 1): 1 - p}


def rules():
    for p in BITS:
        for index in range(16):
            table = {ab: (index >> k) & 1 for k, ab in enumerate(READINGS)}
            agrees = all(table[ab] == y for ab, y in demos(p).items())
            invariant = all(table[a, b] == table[1-a, 1-b] for a, b in READINGS)
            misses = sum(table[a, b] != (p if a == b else 1-p)
                         for a, b in READINGS if (a, b) not in demos(p))
            yield p, index, int(agrees), int(invariant), misses


def infer(p):
    options = [i for q, i, fit, inv, _ in rules() if q == p and fit and inv]
    if len(options) != 1:
        raise ValueError(options)
    return {ab: (options[0] >> k) & 1 for k, ab in enumerate(READINGS)}


def ask(world, q):
    i, j = PAIRS[q]
    return world[i], world[j]


def truth(p, world, original):
    a, b = ask(world, original)
    return int((a == b) == bool(p))


def routes():
    # The answer stage sees just the lesson and two bits. It never reads
    # the true pair or the query identity. Precompute the individual decisions.
    lessons = [infer(p) for p in BITS]
    decisions = [[lesson[ask(w, q)] for lesson in lessons for w in WORLDS]
                 for q in range(6)]
    target = [[truth(p, w, i) for p in BITS for w in WORLDS] for i in range(6)]
    for route in product(range(6), repeat=6):
        score = sum(x == y for i, q in enumerate(route)
                    for x, y in zip(decisions[q], target[i]))
        hits = sum(i == q for i, q in enumerate(route))
        yield ''.join(map(str, route)), len(set(route)), hits, score


def balances():
    for i, p in product(range(6), BITS):
        for code in range(9):
            labels = [truth(p, w, i) for w in WORLDS if not code or
                      w[(code-1)//2] == (code-1) % 2]
            yield i, p, code, len(labels), sum(labels)


def conditional():
    for i, q, p, v in product(range(6), range(6), BITS, range(4)):
        labels = [truth(p, w, i) for w in WORLDS if ask(w, q) == READINGS[v]]
        yield i, q, p, v, len(labels), sum(labels)


def summary():
    by_size = {}
    for key, size, hits, score in routes():
        rec = by_size.setdefault(size, dict(total=0, best=-1, maximizers=0))
        rec['total'] += 1
        if score > rec['best']:
            rec.update(best=score, maximizers=0)
        rec['maximizers'] += score == rec['best']
    masks = []
    for p in BITS:
        masks.append([sum(1 << i for q, i, fit, inv, _ in rules()
                          if p == q and fit and (inv or not need))
                      for need in (False, True)])
    return dict(capacity=by_size, lesson_masks=masks,
                zero_or_one_balanced=sum(n == 2*k for *_, n, k in balances()),
                wrong_pair_balanced=sum(i != q and n == 2*k for i, q, _, _, n, k in conditional()))


if __name__ == "__main__":
    if sys.argv[1:] == ["rows"]:
        for panel in (routes, rules, balances, conditional):
            for row in panel():
                print(*row)
    else:
        print(json.dumps(summary(), sort_keys=True, indent=2))
