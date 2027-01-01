"""Replay with a separate ordered decision-tree compiler and direct grouping."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, permutations
from pathlib import Path
import json

from . import reader

ORDERS = tuple(permutations(range(4)))
MASKS = sorted(range(16384), key=lambda x: (x.bit_count(), x))
# Bit j is set if the j-th candidate panel contains the given index.
CONTAINS = [int(''.join('1' if m >> i & 1 else '0' for m in reversed(MASKS)), 2)
            for i in range(14)]


def simulate(values, order):
    """Split the 16 assignments. Equal low and high subtables need no read."""
    paths = [() for _ in values]

    def visit(rows, level, prefix):
        if all(values[x] == values[rows[0]] for x in rows):
            for x in rows:
                paths[x] = prefix
            return
        site = 2**order[level]
        lo = [x for x in rows if x & site == 0]
        hi = [x for x in rows if x & site]
        if all(values[i] == values[j] for i, j in zip(lo, hi, strict=True)):
            visit(rows, level+1, prefix)
        else:
            visit(lo, level+1, prefix + (site,))
            visit(hi, level+1, prefix + (site,))

    visit(list(range(16)), 0, ())
    return tuple(len(p) for p in paths[1:15]), (paths[0], paths[15])


def levels(route):
    touched = tuple(frozenset(p) for p in route)
    return (route, tuple(sum(k) for k in touched),
            tuple(bool(k.intersection({4, 8})) for k in touched))


@lru_cache(None)
def includes_some(bits):
    if not bits:
        return 0
    return CONTAINS[bits.bit_length()-1] | includes_some(bits ^ (1 << (bits.bit_length()-1)))


def first_feasible(by_record):
    # Exhaust all 16384 panels simultaneously in cardinality / mask order.
    feasible = (1 << len(MASKS)) - 1
    for a, b in combinations(by_record, 2):
        if by_record[a] != by_record[b]:
            diff = sum(2**i for i in range(14) if a[i] != b[i])
            feasible &= includes_some(diff)
    return MASKS[(feasible & -feasible).bit_length() - 1]


def audit():
    if sha256(Path(reader.__file__).read_bytes()).hexdigest() != (
            '886634aef99eff8db9132d04dc1ad474a5ef74bdb07e0cf8b33ba0c3184e18f5'):
        raise ValueError('reader differs from freeze')
    metrics = [Counter() for _ in range(3)]
    sizes, widths = Counter(), Counter()
    clauses = Counter()
    for table in range(32768, 65536, 2):
        values = [int(x) for x in f'{table:016b}'[::-1]]
        actual = [simulate(values, o) for o in ORDERS]
        archive = defaultdict(set)
        for record, path in actual:
            archive[record].add(path)
        rows = tuple(reader.models(table))
        full = reader.group(rows)
        assert full == archive
        minimum = reader.minimum(full)
        assert minimum == first_feasible(archive)
        sizes[minimum.bit_count()] += 1
        sparse = reader.group(rows, minimum)
        blind = reader.project(reader.infer(reader.group(rows, 0), ()))
        truths = [levels(path) for _, path in actual]
        counts = [Counter(t[i] for t in truths) for i in range(3)]
        all_exact = [True]*3
        for (record, path), truth in zip(actual, truths, strict=True):
            key = tuple(record[j] for j in range(14) if minimum & 2**j)
            predicted = reader.infer(sparse, key)
            assert predicted == archive[record]
            result = reader.project(predicted)
            widths[len(predicted)] += 1
            for i, c in enumerate(metrics):
                assert blind[i] == counts[i].keys()
                assert result[i] == {levels(p)[i] for p in archive[record]}
                assert truth[i] in result[i]
                exact = len(result[i]) == 1
                all_exact[i] &= exact
                c['without'] += len(blind[i]) == 1
                c['with'] += exact
                c['new'] += exact and len(blind[i]) > 1
                # For each old order, exactly this many new orders disagree.
                c['wrong_if_substituted'] += 24 - counts[i][truth[i]]
            clauses['known_sites_unknown_order'] += len(result[1]) == 1 and len(result[0]) > 1
            clauses['known_outside_unknown_sites'] += len(result[2]) == 1 and len(result[1]) > 1
        for i, c in enumerate(metrics):
            c['tables_fully_resolved'] += all_exact[i]
    return dict(tables=16384, old_cases=16384*24, paired_cases=16384*24*24,
                targets=dict(zip(('order', 'sites', 'outside'), metrics, strict=True)),
                partial=clauses, minimum_receipts=sizes, remaining_routes=widths)


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2, sort_keys=True))
