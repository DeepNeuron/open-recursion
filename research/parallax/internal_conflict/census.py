"""Enumerate synthetic tables, filled-in timelines and labeled pairs."""
from collections import Counter, defaultdict
from itertools import product
import json
import sys

BITS = (0, 1)
N = 8
PAIRS = ((0, 3), (0, 1), (2, 3), (0, 2), (1, 3))


def bits(n, k):
    return [(n >> i) & 1 for i in range(k)]


def mask(items):
    return sum(1 << i for i in set(items))


def policies():
    # Four successive bits within each probe are Y00,Y10,Y01,Y11.
    for key in range(1 << 16):
        signed = [0] * 5
        interaction = 0
        for i in range(4):
            cells = bits(key >> (4*i), 4)
            ds = [cells[j] - cells[k] for k, j in PAIRS]
            for j, d in enumerate(ds):
                if d:
                    signed[j] |= 1 << (2*i + int(d < 0))
            if ds[1] != ds[2]:
                interaction |= 1 << i
        yield key, *signed, interaction


def partial_tables():
    for n in range(81):
        seen = [(n // 3**i) % 3 for i in range(4)]
        pool = [k for k in range(16)
                if all(d == 0 or d == b+1 for d, b in zip(seen, bits(k, 4)))]
        yield n, mask(pool)


def stats(seq):
    switches = [t for t in range(1, len(seq)) if seq[t] != seq[t-1]]
    up = sum(seq[t] for t in switches)
    elapsed = len(seq) - 1
    return elapsed, len(switches), up, len(switches)-up, sum(seq[:-1]), elapsed-max(switches, default=0)


def traces():
    for t in range(1, N+1):
        for k in range(2**t):
            yield k, *stats(bits(k, t) + [0])


def gaps():
    for t in range(1, N+1):
        for start in BITS:
            for n in range(3**(t-1)):
                digits = [(n // 3**i) % 3 for i in range(t-1)]
                options = [BITS if not d else (d-1,) for d in digits]
                values = {stats((start,) + middle + (0,))[1] for middle in product(*options)}
                yield t, start, n, min(values), max(values), mask(values)


def populations():
    for n in range(1, N+1):
        groups = defaultdict(set)
        for x, y in product(range(2**n), repeat=2):
            groups[x.bit_count(), y.bit_count()].add((x ^ y).bit_count())
        for (a, b), values in sorted(groups.items()):
            yield n, a, b, min(values), max(values), mask(values)


def summary():
    count = Counter()
    for _, diag, clean, carried, env0, env1, inter in policies():
        state = clean | carried
        count['total'] += 1
        count['natural_change'] += bool(diag)
        count['natural_only_external'] += bool(diag and not state)
        count['state_without_natural'] += bool(state and not diag)
        count['only_when_context_carried'] += bool(carried and not clean)
        count['any_interaction'] += bool(inter)
        count['opposed_state_signs'] += bool(((clean & 85) << 1) & carried or
                                             ((carried & 85) << 1) & clean)
        count['state_only_later'] += bool(state and not (state & 0x33))
        count['state_only_far'] += bool(state and not (state & 0x0f))
        count['state_no_external'] += bool(state and not (env0 | env1))
        count['unchanged_everywhere'] += not (state or env0 or env1)
    partial = list(gaps())
    panels = list(populations())
    return dict(policies=dict(count), partial_tables=sum(1 for _ in partial_tables()),
                full_traces=sum(1 for _ in traces()), sampled_traces=len(partial),
                reversal_count_ambiguous=sum(lo != hi for *_, lo, hi, _ in partial),
                max_hidden=max(hi-lo for *_, lo, hi, _ in partial),
                marginal_pairs=len(panels),
                ambiguous_pairs=sum(lo != hi for *_, lo, hi, _ in panels))


if __name__ == '__main__':
    if sys.argv[1:] == ['rows']:
        for grid in (policies, partial_tables, traces, gaps, populations):
            for row in grid():
                print(*row)
    else:
        print(json.dumps(summary(), indent=2, sort_keys=True))
