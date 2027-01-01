"""Compare to every labeled transition function, without using the orbit formula."""

from itertools import combinations, product

from .infer import EXAMPLE, infer


def audit(n: int) -> tuple[int, int]:
    times = range(2 * n + 1)
    pairs = tuple(combinations(range(n + 1), 2))
    # Explicit trajectories under all labeled n-state maps, starting at 0.
    # Canonicalize equality only after simulation. Unreachable states are allowed.
    behaviors = {}
    for table in product(range(n), repeat=n):
        trace = [0]
        for _ in range(2 * n):
            trace.append(table[trace[-1]])
        key = tuple(trace.index(t) for t in trace)
        collisions = sum(1 << k for k, (i, j) in enumerate(pairs) if trace[i] == trace[j])
        behaviors[key] = collisions

    inputs = 0
    for mask in range(1 << len(pairs)):
        # All available reports from different sources, then grouped by earlier time.
        for grouped in (False, True):
            groups = {}
            reports = {}
            for k, pair in enumerate(pairs):
                if mask & (1 << k):
                    key = str(pair[0] if grouped else k)
                    groups[key] = groups.get(key, 0) | (1 << k)
                    reports[key] = reports.get(key, ()) + (pair,)
            for faults in (0, 1):
                expected = {t for t, hits in behaviors.items()
                            if sum(bool(g & hits) for g in groups.values()) <= faults}
                result = infer(n, reports, faults)
                actual = {tuple(x.state(t) for t in times) for x in result.survivors}
                if actual != expected or len(actual) != len(result.survivors):
                    raise AssertionError((reports, faults, actual, expected))
                for i, j in combinations(times, 2):
                    answers = {t[i] == t[j] for t in expected}
                    verdict = {frozenset(): "inconsistent", frozenset({True}): "same",
                               frozenset({False}): "different",
                               frozenset({False, True}): "unknown"}[frozenset(answers)]
                    if result.verdict(i, j) != verdict:
                        raise AssertionError((reports, faults, i, j))
                inputs += 1
    return inputs, inputs * len(tuple(combinations(times, 2)))


def six_state_oracle():
    """Check the sparse panel on all 6^6 functions, extending to time 25."""
    compatible = 0
    for table in product(range(6), repeat=6):
        x = [0]
        for _ in range(25):
            x.append(table[x[-1]])
        if sum(any(x[i] == x[j] for i, j in claims) for claims in EXAMPLE.values()) <= 1:
            if len(set(x[:6])) != 6 or x[6] != 0:
                raise AssertionError(table)
            compatible += 1
    return compatible


if __name__ == "__main__":
    for size in range(1, 5):
        print(size, *audit(size))
    print("compatible six-state tables", six_state_oracle())
