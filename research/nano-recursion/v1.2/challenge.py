"""Independent unit matching, intersection rules and shallow shortcuts."""
from collections import Counter
import json
from math import isfinite
from random import Random
from audit import ROOT, require, build, render


def support(masks):
    """All edges in a perfect matching, by prefix/suffix reachability."""
    reachable = [{0}]
    for mask in masks:
        reachable.append({s | bit for s in reachable[-1] for bit in BITS
                          if mask & bit and not s & bit})
    if 511 not in reachable[-1]:
        return None
    viable = {511}
    out = [0] * 9
    for j in reversed(range(9)):
        prev = set()
        for s in reachable[j]:
            for bit in BITS:
                if masks[j] & bit and not s & bit and s | bit in viable:
                    out[j] |= bit
                    prev.add(s)
        viable = prev
    return out


BITS = [1 << i for i in range(9)]
ROWS = [list(range(i, i+9)) for i in range(0, 81, 9)]
COLS = [list(c) for c in zip(*ROWS)]
BOXES = [[9*(r+i)+c+j for i in range(3) for j in range(3)]
         for r in (0,3,6) for c in (0,3,6)]
GROUPS = ROWS + COLS + BOXES
CROSS = [[(set(u) & set(v), set(v) - set(u)) for v in GROUPS
          if len(set(u) & set(v)) == 3] for u in GROUPS]


def matching(board, locked=False):
    masks = [511 if c == '0' else BITS[int(c)-1] for c in board]
    while True:
        before = masks.copy()
        for group, overlaps in zip(GROUPS, CROSS):
            values = support([masks[i] for i in group])
            if values is None:
                return 'fail'
            for i, mask in zip(group, values):
                masks[i] = mask
            if locked:
                for bit in BITS:
                    positions = {i for i in group if masks[i] & bit}
                    for common, outside in overlaps:
                        if positions <= common:
                            for i in outside:
                                masks[i] &= ~bit
        if masks == before:
            if all(m.bit_count() == 1 for m in masks):
                return 'solved'
            return 'stall'


def refutation(board):
    """One pivot, all digits legal in the ORIGINAL board. No nested guesses."""
    if matching(board, True) == 'fail':
        return 'direct'
    pivots = []
    for i, c in enumerate(board):
        if c == '0':
            opts = set('123456789') - {board[j] for u in GROUPS if i in u for j in u}
            if len(opts) >= 2:
                pivots.append((len(opts), i, ''.join(sorted(opts))))
    for _, i, opts in sorted(pivots):
        if all(matching(board[:i] + d + board[i+1:], True) == 'fail' for d in opts):
            return [i, opts]
    return None


def inputs(rows, seed):
    """Give a scorer only the shuffled 81-digit boards, one per line."""
    boards = [b for row in rows for b in row[2:4]]
    Random(seed).shuffle(boards)
    return boards


def score(rows, boards, scores):
    """Larger means more impossible. Ties count half."""
    require(len(boards) == len(scores) == 2*len(rows) and
            set(boards) == {b for row in rows for b in row[2:4]} and
            all(isfinite(s) for s in scores), 'bad score coverage')
    lookup = dict(zip(boards, scores))
    wins = sum(lookup[a] < lookup[b] for _, _, a, b, _ in rows)
    ties = sum(lookup[a] == lookup[b] for _, _, a, b, _ in rows)
    return [wins, ties, len(rows)-wins-ties]


def measure(rows, strata):
    joint = Counter()
    locked = {}
    for row, case in zip(rows, strata, strict=True):
        idx, _, a, b, _ = row
        require(idx == case['source'], 'source')
        pair = [matching(a), matching(b)]
        require(pair == case['hall'], f'matching disagrees on {idx}')
        if pair == ['stall', 'stall']:
            x, y = matching(a, True), matching(b, True)
            require(x != 'fail' and y != 'solved', 'intersection contradiction')
            locked[idx] = [x, y]
        joint['/'.join(pair)] += 1
    probes = {}
    counts = Counter()
    for (idx, _, a, b, _), case in zip(rows, strata, strict=True):
        if case['hall'][1] == 'fail':
            probes[idx] = 'unit'
        else:
            probes[idx] = refutation(b)
        counts[str(probes[idx]) if not isinstance(probes[idx], list) else 'branch'] += 1
        if locked.get(idx) == ['stall', 'stall']:
            require(refutation(a) is None, 'false contradiction')
    expected = json.loads((ROOT / 'pivots.json').read_text())
    require({str(k): v for k, v in probes.items() if v != 'unit'} == expected,
            'pivot or intersection result mismatch')
    print('one-cell pivot and digits', {k: v for k, v in probes.items() if isinstance(v, list)})
    print('impossible board breakdown', dict(counts))
    print('independent matching', dict(joint))
    print('intersection control on joint survivors', locked)

    def candidates(b):
        return sum(len(set("123456789") - {b[j] for u in GROUPS if i in u for j in u})
                   for i, c in enumerate(b) if c == '0')

    for label, fn in [('blank count', lambda b: b.count('0')),
                      ('digit concentration', lambda b: sum(b.count(d)**2 for d in '123456789')),
                      ('candidate count', candidates)]:
        boards = inputs(rows, 4218)
        print(label, 'W/T/L', score(rows, boards, [fn(b) for b in boards]))


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--seed', type=int, default=4218)
    group = p.add_mutually_exclusive_group()
    group.add_argument('--export', action='store_true')
    group.add_argument('--scores', type=str)
    args = p.parse_args()
    rows = build(full=False)
    require(render(rows) == (ROOT / 'pairs.txt').read_text(), 'pair mismatch')
    strata = json.loads((ROOT / 'strata.json').read_text())['cases']
    require([case['source'] for case in strata] == [row[0] for row in rows],
            'stratum alignment')
    if args.export:
        print(*inputs(rows, args.seed), sep='\n')
    elif args.scores:
        from pathlib import Path
        boards, values = [], []
        for line in Path(args.scores).read_text().splitlines():
            board, value = line.split()
            boards.append(board)
            values.append(float(value))
        print('all W/T/L', score(rows, boards, values))
        lookup = dict(zip(boards, values))
        for key in ('review', 'singles', 'hall'):
            subset = [row for row, case in zip(rows, strata, strict=True)
                      if case[key][:2] == ['stall', 'stall']]
            sub = inputs(subset, args.seed)
            print(key, 'both stall W/T/L', score(subset, sub, [lookup[b] for b in sub]))
    else:
        measure(rows, strata)
