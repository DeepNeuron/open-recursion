"""Coincidence measurements on circular binary records. First character is tick 0."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path

ROOT = Path(__file__).parent
MENU = json.loads((ROOT / 'menu.json').read_text())


def rotate(s, k):
    k %= len(s)
    return s[k:] + s[:k]


def canonical(s):
    return min(rotate(s, k) for k in range(len(s)))


@lru_cache(None)
def arms(s):
    return tuple(int(rotate(s, -d), 2) for d in range(len(s)))


def count(s, taps):
    copies = arms(s)
    acc = (1 << len(s)) - 1
    for d in taps:
        acc &= copies[d % len(s)]
    return acc.bit_count()


def old(s):
    return tuple(count(s, (0, d)) for d in range(len(s)))


def designs(n, k):
    for last in range(k-1, n):
        for inner in combinations(range(1, last), k-2):
            yield (0, *inner, last)


def invent(a, b):
    """Rival descriptions only. Unknown live record is never supplied here."""
    assert len(a) == len(b) and old(a) == old(b)
    if canonical(a) == canonical(b):
        return None
    for width in range(3, len(a)+1):
        for taps in designs(len(a), width):
            if count(a, taps) != count(b, taps):
                return taps
    return None


def direct(s, taps):
    return sum(all(s[(t-d) % len(s)] == '1' for d in taps) for t in range(len(s)))


def decide(x, y, observed):
    if type(observed) is not int or x == y:
        return None
    return 0 if observed == x else 1 if observed == y else None


def classes(n):
    grouped = defaultdict(list)
    for m in range(1 << n):
        s = format(m, f'0{n}b')
        if canonical(s) == s:
            grouped[old(s)].append(s)
    return grouped


def pairs(n):
    for group in classes(n).values():
        yield from combinations(group, 2)


def census():
    hist, examples, by_length, totals = Counter(), {}, {}, Counter()
    for n in MENU['lengths']:
        groups = classes(n)
        row = Counter(classes=sum(map(len, groups.values())),
                      groups=sum(len(g)>1 for g in groups.values()))
        for signature, group in groups.items():
            for a, b in combinations(group, 2):
                row['pairs'] += 1
                assert all(tuple(direct(s, (0,d)) for d in range(n)) == signature
                           for s in (a, b))
                taps = invent(a, b)
                if taps is None:
                    row['unresolved'] += 1
                    continue
                k = len(taps)
                # Brute check without anchoring or reusing the bitset evaluator.
                for j in range(3, k):
                    assert all(direct(a, r) == direct(b, r)
                               for r in combinations(range(n), j))
                x, y = direct(a, taps), direct(b, taps)
                assert x != y and (x, y) == (count(a, taps), count(b, taps))
                row['separated'] += 1
                row['baseline'] += direct(a, MENU['baseline']) != direct(b, MENU['baseline'])
                row['marginOne'] += abs(x-y) == 1
                hist[str(k)] += 1
                examples.setdefault(str(k), dict(a=a, b=b, old=signature, taps=taps, counts=[x,y]))
                for truth, s in enumerate((a, b)):
                    for phase in range(n):
                        raw = rotate(s, phase)
                        val = direct(raw, taps)
                        answer = decide(x, y, val)
                        row['withheld' if answer is None else 'correct' if answer == truth else 'wrong'] += 1
        by_length[str(n)] = row
        totals.update(row)
    return dict(totals=totals, widths=hist, examples=examples, byLength=by_length)


if __name__ == '__main__':
    print(json.dumps(census(), indent=2))
