"""Direct completion tests and forward simulation of the hidden controller."""
from collections import Counter
from functools import lru_cache, reduce
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from operator import and_
from pathlib import Path

from . import reader

INPUTS = tuple(tuple(reversed(x)) for x in product((0, 1), repeat=4))
ORDERS = tuple(permutations(range(4)))
SUBSETS = tuple(s for n in range(5) for s in combinations(range(4), n))
FIXED = tuple(sum(2**j for j in s)
              for n in range(9) for s in combinations(range(8), n))


def direct(values):
    minimal = []
    for group in SUBSETS:
        if any(set(a).issubset(group) for a in minimal):
            continue
        if all(values[i] == g for g in (0, 1) for i, row in enumerate(INPUTS)
               if all(row[j] == g for j in group)):
            minimal.append(group)
    return tuple(sorted(sum(2**j for j in group) for group in minimal))


def simulator(values):
    """Build a priority evaluator without using the reader's bit-parallel logic."""
    @lru_cache(None)
    def relevant(rows):
        if len({values[i] for i in rows}) == 1:
            return ()
        result = []
        for j in range(4):
            # If dropping a column leaves conflicting duplicate rows, it matters.
            reduced = {(INPUTS[i][:j] + INPUTS[i][j+1:], values[i]) for i in rows}
            if len(reduced) > len({row for row, _ in reduced}):
                result.append(j)
        return tuple(result)

    @lru_cache(None)
    def execute(rows, order, goal):
        choices = relevant(rows)
        if not choices:
            assert all(values[i] == goal for i in rows)
            return 0
        port = next(j for j in order if j in choices)
        remaining = tuple(i for i in rows if INPUTS[i][port] == goal)
        return 2**port + execute(remaining, order, goal)

    def run(order):
        return tuple(execute(tuple(range(16)), order, goal) for goal in (0, 1))
    return run


@lru_cache(None)
def fixed(words):
    return next(k.bit_count() for k in FIXED if len({k & w for w in words}) == len(words))


@lru_cache(maxsize=65536)
def feasible(words, depth):
    """Independent decision problem. Can any coordinate tree fit this height?"""
    if len(words) <= 1:
        return True
    if len(words) > 2**depth:
        return False
    for j in reversed(range(8)):
        buckets = [[], []]
        for w in words:
            buckets[w >> j & 1].append(w)
        if all(buckets) and all(feasible(tuple(b), depth-1) for b in buckets):
            return True
    return False


def audit():
    digest = sha256(Path(reader.__file__).read_bytes()).hexdigest()
    if digest != '0d414763c83e24f983665a66d001df05a2dafaf6845ae8cae6d93efcef946569':
        raise ValueError('frozen reader changed')
    tables, runs, depths, sizes, calls = (Counter() for _ in range(5))
    for pattern in product((0, 1), repeat=14):
        values = (0, *pattern, 1)
        family, possible = reader.calibrate(values.__getitem__)
        assert family == direct(values)
        common = reduce(and_, family)
        necessary = all(k & 12 for k in family)
        vulnerable = tuple(sum(1 << j for j in range(4) if values[x ^ (1 << j)] != goal)
                           for goal, x in enumerate((0, 15)))
        assert common == (vulnerable[0] | vulnerable[1])
        run = simulator(values)
        executions = [run(order) for order in ORDERS]
        expected = tuple(sorted({a + 16*b for a, b in executions}))
        assert possible == expected
        ambiguous = any(len({bool(pair[g] & 12) for pair in executions}) > 1 for g in (0, 1))
        adaptive = reader.plan(possible)[0]
        preset = fixed(possible)
        assert adaptive <= preset
        depths[f'{adaptive}/{preset}'] += 1
        sizes[len(family)] += 1
        tables.update(total=1, multiple_supports=len(family) > 1,
                      external_required=necessary,
                      required_without_individual=necessary and not (common & 12),
                      no_single_failures=common == 0,
                      ambiguous_access=len(possible) > 1,
                      ambiguous_external=ambiguous, adaptive_gain=adaptive < preset)
        longest = 0
        for zero, one in executions:
            def delay(goal, j):
                return bool((zero, one)[goal] & (1 << j))

            recovered, log = reader.identify(possible, delay)
            assert recovered == zero + 16*one
            assert len(set(q for q, _ in log)) == len(log)
            longest = max(longest, len(log))
            calls[len(log)] += 1
            outside = (zero | one) & 12
            runs.update(total=1, access_changes=zero != one,
                        outside_on_some_trial=bool(outside),
                        external_use_changes=bool(zero & 12) != bool(one & 12),
                        outside_despite_internal_support=bool(outside) and not necessary,
                        outside_without_external_failure=bool(outside) and not (common & 12),
                        outside_without_any_failure=bool(outside) and common == 0)
        assert longest == adaptive
        assert not adaptive or not feasible(expected, adaptive - 1)
    return dict(tables=tables, executions=runs, support_counts=sizes,
                timing_queries=calls, worst_adaptive_vs_fixed=depths,
                timing_total=sum(n*v for n, v in calls.items()))


if __name__ == '__main__':
    print(json.dumps(audit(), sort_keys=True, indent=2))
