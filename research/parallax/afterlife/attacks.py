"""Separate set-based oracle. No shared reader, lookup tables or experiment imports."""
from itertools import combinations, product
import json

TYPES = frozenset("ABCD")
TARGETS = [frozenset(x) for x in combinations("ABCD", 2)]
PROPERTIES = [frozenset(x) for k in range(5) for x in combinations("ABCD", k)]


def label(pair, positives, mixed):
    return (len(pair & positives) == 1) == mixed


def evaluate(mode, worlds=PROPERTIES):
    # Early request vs private memory used to select immediately before reading.
    scores = [0, 0]
    for target, positives, mixed in product(TARGETS, worlds, (True, False)):
        original = TARGETS[0] if mode == 'reset_before' else target
        ticket = original
        record = original
        if mode in ('erase_record', 'erase_both', 'reminder', 'presentation'):
            record = TARGETS[0]
        if mode in ('erase_both', 'reminder', 'presentation'):
            ticket = TARGETS[0]
        if mode == 'redirect':
            ticket = TYPES - original
        if mode == 'reminder':
            ticket = record = target  # excluded side channel from archive
        truth = label(target, positives, mixed)
        for r, request in enumerate((ticket, record)):
            guess = label(request, positives, mixed)
            if mode == 'presentation':
                # Intentionally invalid. A formatter with access to the gold
                # label chooses the order of the two demonstrations.
                first_demo = '00' if truth else '01'
                guess = first_demo == '00'
            scores[r] += guess == truth
    return scores


def adaptive():
    # Build observed transcript cells, then inspect all outcomes in each.
    pure = ambiguous = perfect = 0
    for target in TARGETS:
        for first, left, right in product("ABCD", repeat=3):
            cells = {}
            for w in PROPERTIES:
                a = first in w
                second = right if a else left
                key = a, second in w
                cells.setdefault(key, []).append(label(target, w, True))
            all_pure = True
            for (a, _), values in cells.items():
                covered = {first, right if a else left} == target
                assert (len(set(values)) == 1) == covered
                if covered:
                    pure += 1
                else:
                    assert sum(values)*2 == len(values)
                    ambiguous += 1
                    all_pure = False
            perfect += all_pure
    return dict(pure=pure, ambiguous=ambiguous, perfect=perfect)


def profiles(worlds):
    return len({tuple(label(q, w, True) for w in worlds) for q in TARGETS})


def run():
    modes = ('normal', 'reset_before', 'erase_record', 'erase_both', 'redirect',
             'reminder', 'presentation')
    ablations = {m: evaluate(m) for m in modes}
    panels = {}
    for name, counts in [('balanced', (2,)), ('outside', (0, 1, 3, 4)),
                         ('odd', (1, 3)), ('all', range(5))]:
        worlds = [w for w in PROPERTIES if len(w) in counts]
        panels[name] = dict(cases=len(worlds)*12, complementary=evaluate('redirect', worlds)[0],
                            profiles=profiles(worlds))
    return dict(queued_then_delayed=ablations, shift=panels, adaptive=adaptive())


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
