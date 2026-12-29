"""Exhaustive cash-flow simulator. True/1 denotes a booked slot."""
from collections import Counter
from itertools import product
import json
from math import comb
import sys


def complement(word):
    return tuple(1 - x for x in word)


def simulate(word, reserve, *, grant=0, before=1, binding=True):
    """Return the first failure day, or zero. A late grant cannot revive a path."""
    for day, slot in enumerate(word, 1):
        if day == before and binding:
            reserve += grant
        reserve += 2 * slot - 1
        if reserve < 0:
            return day
    return 0


def capital(word):
    # Find the first viable reserve by repeated trials, without prefix extrema.
    return next(b for b in range(len(word) + 1) if not simulate(word, b))


def docket(k, reverse, x, y):
    safe = (0, 1) * (2 * k)
    exposed = (0,) * k + (1,) * (2 * k) + (0,) * k
    left, right = (exposed, safe) if reverse else (safe, exposed)
    a = complement(left) if x else left
    b = complement(right) if y else right
    return a, complement(a), b, complement(b)


def panels(emit=None):
    rows = snapshots = 0
    for k in range(1, 9):
        laws = []
        for rev in (0, 1):
            days = [Counter() for _ in range(4 * k)]
            for x, y in product((0, 1), repeat=2):
                words = docket(k, rev, x, y)
                assert all(sum(w) == 2*k for w in words)
                failures = [simulate(w, k - 1) for w in words]
                # At b=0 the alternating calendar that starts with a slot survives.
                phase = y if rev else x
                alternating = [k == 1 and phase == first for first in (0, 1)]
                expected = [True, True] + alternating if rev else alternating + [True, True]
                assert list(map(bool, failures)) == expected
                assert all(not simulate(w, k) for w in words)
                for day, slots in enumerate(zip(*words, strict=True), 1):
                    days[day - 1][slots] += 1
                    if emit:
                        emit(",".join(map(str, ["D", k, rev, x, y, day, *slots,
                                                *map(sum, words), *failures])))
                    rows += 1
            laws.append(days)
        assert laws[0] == laws[1]
        for day in laws[0]:
            assert day == Counter((x, 1-x, y, 1-y)
                                  for x, y in product((0, 1), repeat=2))
            snapshots += 1
    return {"docket_rows": rows, "matched_days": snapshots}


def replay(emit=None):
    words = rows = failures = both = 0
    for m in range(9):
        counts = Counter()
        for code in range(1 << (2*m)):
            if code.bit_count() != m:
                continue
            word = tuple(int(c) for c in f"{code:0{2*m}b}") if m else ()
            opposite = complement(word)
            need, other = capital(word), capital(opposite)
            words += 1
            for b in range(m + 1):
                fail, alt = simulate(word, b), simulate(opposite, b)
                counts[b] += bool(fail)
                failures += bool(fail)
                both += bool(fail and alt)
                if emit:
                    emit(f"C,{m},{code},{b},{need},{other},{fail},{alt},"
                         f"{max(0, need-b)},{max(0, other-b)}")
                rows += 1
        for b in range(m + 1):
            assert counts[b] == comb(2*m, m+b+1)
    return {"words": words, "calendar_rows": rows, "failures": failures,
            "both_fail": both, **panels(emit)}


if __name__ == "__main__":
    if sys.argv[1:] == ["rows"]:
        replay(print)
    else:
        print(json.dumps(replay(), indent=2, sort_keys=True))
