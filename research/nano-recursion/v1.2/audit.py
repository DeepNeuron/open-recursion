"""Frozen matched-pair audit. Python 3.11+, standard library only."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = "7dc4cb51c7fc1f4abd89f06594c6f4255f79f30aee65ea8614b2c5b410b8e4ff"
CELLS = range(81)
DIGITS = set("123456789")
UNITS = [tuple(i for i in CELLS if key(i) == n)
         for key in (lambda i: i // 9, lambda i: i % 9,
                     lambda i: i // 27 * 3 + i % 9 // 3) for n in range(9)]
PEERS = [set().union(*(u for u in UNITS if i in u)) - {i} for i in CELLS]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def cell_count(board):
    """Branch on the smallest cell domain. Saturate at two completions."""
    if any(board[i] != '0' and any(board[j] == board[i] for j in PEERS[i])
           for i in CELLS):
        return 0
    grid = list(board)

    def visit():
        best, choices = None, None
        for i, value in enumerate(grid):
            if value != '0':
                continue
            options = DIGITS.difference(grid[j] for j in PEERS[i])
            if not options:
                return 0
            if choices is None or len(options) < len(choices):
                best, choices = i, options
                if len(options) == 1:
                    break
        if best is None:
            return 1
        total = 0
        for d in sorted(choices):
            grid[best] = d
            total += visit()
            grid[best] = '0'
            if total >= 2:
                return 2
        return total
    return visit()


def cover_count(board):
    """Algorithm X. Construct the 324 obligations independently of PEERS."""
    cols = {k: set() for k in range(324)}
    rows = {}
    for i, clue in enumerate(board):
        r, c = divmod(i, 9)
        for d in range(9):
            if clue not in ('0', str(d + 1)):
                continue
            row = (i, d)
            rows[row] = (i, 81 + 9*r+d, 162 + 9*c+d, 243 + 9*(3*(r//3)+c//3)+d)
            for k in rows[row]:
                cols[k].add(row)

    def visit():
        if not cols:
            return 1
        pivot = min(cols, key=lambda k: len(cols[k]))
        total = 0
        for row in sorted(cols[pivot]):
            removed = {}
            for c in rows[row]:
                for y in cols[c]:
                    for k in rows[y]:
                        if k != c:
                            cols[k].remove(y)
                removed[c] = cols.pop(c)
            total += visit()
            if total >= 2:
                return 2  # all ancestors immediately return as well
            for c in reversed(removed):
                cols[c] = removed[c]
                for y in cols[c]:
                    for k in rows[y]:
                        if k != c:
                            cols[k].add(y)
        return total
    return visit()


def domains(board):
    return [{d} if d != '0' else DIGITS.difference(board[j] for j in PEERS[i])
            for i, d in enumerate(board)]


def singles(board, hidden=False):
    """Synchronous forced moves. Depth counts completed rounds."""
    b = list(board)
    for depth in range(82):
        opts = domains(b)
        moves = {}
        for i, values in enumerate(opts):
            if not values:
                return 'fail', depth
            if b[i] == '0' and len(values) == 1:
                moves[i] = next(iter(values))
        for u in UNITS:
            fixed = [b[i] for i in u if b[i] != '0']
            if len(fixed) != len(set(fixed)):
                return 'fail', depth
            for d in DIGITS.difference(fixed):
                places = [i for i in u if d in opts[i]]
                if not places:
                    return 'fail', depth
                if hidden and len(places) == 1:
                    i = places[0]
                    if moves.setdefault(i, d) != d:
                        return 'fail', depth
        if not moves:
            return ('stall' if '0' in b else 'solved'), depth
        for i, d in moves.items():
            b[i] = d
    raise ValueError("nonterminating singles")


def hall(board):
    """Iterate every Hall subset in each unit, without branching."""
    opts = domains(board)
    while True:
        before = sum(map(len, opts))
        for u in UNITS:
            # Eliminate fixed values before enumerating remaining subsets.
            fixed = [next(iter(opts[i])) for i in u if len(opts[i]) == 1]
            if len(set(fixed)) != len(fixed):
                return 'fail'
            rest = [i for i in u if len(opts[i]) != 1]
            for i in rest:
                opts[i].difference_update(fixed)
            for n in range(1, len(rest) + 1):
                for group in combinations(rest, n):
                    union = set().union(*(opts[i] for i in group))
                    if len(union) < n:
                        return 'fail'
                    if len(union) == n:
                        for j in rest:
                            if j not in group:
                                opts[j] -= union
        after = sum(map(len, opts))
        if after == before:
            return 'solved' if after == 81 else 'stall'


def insert(p, i, d):
    return p[:i] + d + p[i+1:]


def twins(p, s, i, d):
    require(len(p) == len(s) == 81 and set(p) <= DIGITS | {'0'} and
            22 <= 81-p.count('0') <= 28, 'source format')
    require(all({s[j] for j in u} == DIGITS for u in UNITS) and
            all(x in ('0', y) for x, y in zip(p, s)), 'witness')
    require(0 <= i < 81 and p[i] == '0' and d in DIGITS and d != s[i]
            and all(p[j] != d for j in PEERS[i]), 'intervention')
    return insert(p, i, s[i]), insert(p, i, d)


def exact(b, expected):
    counts = cell_count(b), cover_count(b)
    require(counts == (expected, expected), f"solver disagreement {counts} {b}")


def build(full=True):
    raw = (ROOT / 'sources.txt').read_bytes()
    require(sha256(raw).hexdigest() == SOURCE, 'source digest')
    lines = raw.decode().splitlines()
    require(len(lines) == 500, 'denominator')
    rows, seen = [], set()
    counts = Counter()
    for idx, line in enumerate(lines):
        key, pos, p, s, d = line.split()
        i = int(pos)
        require(str(idx) == key and p not in seen, 'source identity')
        a, b = twins(p, s, i, d)
        require(a not in seen and b not in seen, 'duplicate')
        seen.update((p, a, b))
        if full:
            exact(p, 1)
            exact(b, 0)
        neg = singles(b)
        if neg[0] == 'fail':
            counts['immediate' if neg[1] == 0 else 'later'] += 1
            continue
        require(neg[0] == 'stall', 'solved corruption')
        if full:
            exact(a, 1)
        rows.append((idx, i, a, b, s))
    require((counts['immediate'], counts['later'], len(rows)) == (127, 155, 218),
            'review membership')
    return rows


def analyze(rows):
    strata, by_rule = [], {}
    for name, rule in [('review', singles), ('singles', lambda b: singles(b, True)),
                       ('hall', lambda b: (hall(b), None))]:
        tally = Counter()
        for j, (idx, i, a, b, _) in enumerate(rows):
            if name == 'review':
                strata.append({'source': idx})
            (x, m), (y, n) = rule(a), rule(b)
            require(x in ('stall', 'solved') and y in ('stall', 'fail'), 'unsound rule')
            tally[x + '/' + y] += 1
            strata[j][name] = [x, y] if m is None else [x, y, m, n]
        by_rule[name] = dict(tally)
    return {'joint': by_rule, 'cases': strata}


def render(rows):
    return ''.join(' '.join(map(str, row)) + '\n' for row in rows)


def serialize(report):
    cases = ',\n'.join('    ' + json.dumps(c, sort_keys=True) for c in report['cases'])
    joint = json.dumps(report['joint'], sort_keys=True)
    return '{\n  "joint": ' + joint + ',\n  "cases": [\n' + cases + '\n  ]\n}\n'


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    rows = build()
    report = analyze(rows)
    for name, text in [('pairs.txt', render(rows)),
                       ('strata.json', serialize(report))]:
        path = ROOT / name
        if args.write:
            path.write_bytes(text.encode())
        require(path.read_bytes() == text.encode(), name)
    print('500 sources, 500 corruptions, 218 positive twins. Both solvers agree.')
    print(report['joint'])
