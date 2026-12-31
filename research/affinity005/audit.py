"""Compare readout-only inference to actual event positions and deletion replay."""
from collections import defaultdict
from itertools import product
import json

from memory import infer


def play(word, initial=0):
    a = b = 0
    z = initial
    for event in word:
        if event == 'A':
            a += 1
        else:
            assert event == 'B'
            b += 1
            z += a
    return a, b, z


def ground_truth(words, a, b):
    effects = [set() for _ in range(a)]
    relations = [[set() for _ in range(b)] for _ in range(a)]
    for word in words:
        actual = play(word)[2]
        pos_a = [i for i, e in enumerate(word) if e == 'A']
        pos_b = [i for i, e in enumerate(word) if e == 'B']
        for i, p in enumerate(pos_a):
            removed = play(word[:p]+word[p+1:])[2]
            effects[i].add(actual-removed)
            for j, q in enumerate(pos_b):
                relations[i][j].add('<' if p < q else '>')
    rows = [''.join(next(iter(s)) if len(s) == 1 else '?' for s in row)
            for row in relations]
    return len(words), [sorted(s) for s in effects], rows


def census():
    groups = {k: defaultdict(set) for k in ('exact', 'local', 'baseline', 'error')}
    for n in range(13):
        for events in product('AB', repeat=n):
            word = ''.join(events)
            a, b, z = play(word)
            groups['exact'][a, b, z].add(word)
            groups['local'][a, b, None].add(word)
            for initial in (0, 1, 2):
                groups['baseline'][play(word, initial)].add(word)
            for noise in (-1, 0, 1):
                groups['error'][a, b, z+noise].add(word)

    for mode, observations in groups.items():
        stats = dict(records=len(observations), singleton=0, clean_unique=0,
                     ambiguous_forced=0, ambiguous_positive=0,
                     forced=0, pairs=0, mismatches=0, first=None)
        for (a, b, z), words in observations.items():
            size, losses, orders = ground_truth(words, a, b)
            solved = infer(a, b, z, mode)
            if (solved['histories'], solved['losses'], solved['orders']) != (size, losses, orders):
                stats['mismatches'] += 1
                if stats['first'] is None:
                    stats['first'] = [(a, b, z), (size, losses, orders), solved]
            forced = a*b - ''.join(orders).count('?')
            stats['forced'] += forced
            stats['pairs'] += a*b
            if size == 1:
                stats['singleton'] += 1
                stats['clean_unique'] += mode == 'local' or play(next(iter(words)))[2] == z
            else:
                stats['ambiguous_forced'] += forced > 0
                stats['ambiguous_positive'] += any(len(s) == 1 and s[0] > 0 for s in losses)
        yield mode, stats


if __name__ == '__main__':
    print(json.dumps(dict(census()), indent=2))
