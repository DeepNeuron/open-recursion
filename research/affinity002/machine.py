"""A finite diagnostic task. No exposure label enters the solver."""
from itertools import combinations

CHANNELS = tuple(range(6))
PAIRS = tuple(combinations(CHANNELS, 2))


def intervals(ring):
    return tuple(tuple((start+i) % 6 for i in range(size))
                 for size in (1, 2, 3)
                 for start in range(6 if ring else 7-size))


def choose(known, candidates, menu):
    # Ties follow menu order. Only a positive split beats an idle check.
    best, answer = 0, None
    for pool in menu:
        if not known.issuperset(pool):
            continue
        inside = len(candidates.intersection(pool))
        score = inside * (len(candidates) - inside)
        if score > best:
            best, answer = score, pool
    if answer is None:
        return False, (min(candidates - known),)
    return True, answer


def prepare(normal, prior, demo, medium):
    """Operator reads, two single-indicator frames, or two written facts."""
    known = {i: normal[i] for i in prior}
    if medium == 'do':
        assert not set(prior).intersection(demo)
        for i in demo:
            known[i] = normal[i]
    elif medium == 'watch':
        for i in demo:
            frame = tuple(normal[i] if j == i else None for j in CHANNELS)
            known.update((j, bit) for j, bit in enumerate(frame) if bit is not None)
    elif medium == 'read':
        lines = [f'Channel {i} reads {normal[i]}' for i in demo]
        for line in lines:
            _, j, _, bit = line.split()
            known[int(j)] = int(bit)
    else:
        raise ValueError(medium)
    return known


def diagnose(normal, fault, known, menu):
    """Only the machine uses normal and fault. A probe is (under_load, channels)."""
    memory = dict(known)
    remaining = set(CHANNELS)
    trace = []
    for _ in range(4):
        if len(remaining) == 1:
            break
        load, pool = choose(set(memory), remaining, menu)
        trace.append((load, pool))
        observed = sum(normal[i] ^ int(load and i == fault) for i in pool) % 2
        if load:
            expected = sum(memory[i] for i in pool) % 2
            if expected != observed:
                remaining.intersection_update(pool)
            else:
                remaining.difference_update(pool)
        else:
            memory[pool[0]] = observed
        if fault not in remaining:
            raise AssertionError((normal, fault, known, trace, remaining))
    return tuple(trace), tuple(sorted(remaining))
