"""Static camera experiment. Orientations are 0 (normal) or 1 (mirrored)."""
from itertools import combinations

PAIRS = tuple(combinations(range(5), 2))


def comparisons(world):
    return tuple(world[i] ^ world[j] for i, j in PAIRS)


def report(world, faults):
    return tuple(v ^ int(p in faults) for p, v in zip(PAIRS, comparisons(world)))


def decode(record):
    """For each edge from 0, use it and its three edge-disjoint two-hop paths."""
    if len(record) != 10 or not all(type(x) is int and x in (0, 1) for x in record):
        raise ValueError("expected ten binary winners")
    by_pair = dict(zip(PAIRS, record))
    relative = [0]
    for i in range(1, 5):
        votes = [by_pair[0, i]] + [
            by_pair[0, j] ^ by_pair[min(i, j), max(i, j)]
            for j in range(1, 5) if i != j]
        relative.append(int(sum(votes) >= 3))
    if sum(x != y for x, y in zip(record, comparisons(relative))) > 1:
        raise ValueError("no compatible history at the one-error limit")
    return tuple(relative)


def remember(record, budget):
    """The future requested pair is absent here."""
    if budget == 2:
        return ()
    x = decode(record)
    if budget == 0:
        return x[1:]
    if budget == 1:
        return (x[1] ^ x[2] ^ x[3], x[4])
    raise ValueError("budget must be 0, 1 or 2")


def act(memory, pair, ask):
    """Choose a relative flip. ask(i) compares only 0 with i."""
    i, j = pair
    if pair not in PAIRS:
        raise ValueError("expected a sorted camera pair")
    if len(memory) == 4:
        x = (0,) + memory
        return x[i] ^ x[j]
    if len(memory) == 0:
        return (ask(i) if i else 0) ^ ask(j)
    if len(memory) != 2:
        raise ValueError("invalid summary")
    triple, last = memory
    if i == 0:
        return last if j == 4 else ask(j)
    if j == 4:
        return ask(i) ^ last
    return triple ^ ask(6-i-j)
