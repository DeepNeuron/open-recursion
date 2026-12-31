"""Physical oracle. Slot i is bit i. The sink has no bit of its own."""
from itertools import permutations, product


def response(rule, donors, clamp, inhibit=False):
    count = (donors & clamp).bit_count()
    bit = int(count > 0) if rule == "union" else count % 2
    return 1-bit if inhibit and count == 3 else bit


def worlds():
    """Generate graphs by edge masks and compute activations by propagation."""
    slots = tuple(permutations(range(3), 2))
    for switches in product((False, True), repeat=6):
        edges = [(a, b) for (a, b), flag in zip(slots, switches, strict=True) if flag]
        masks = []
        for i in range(3):
            on = {i}
            for _ in range(2):
                on |= {b for a, b in edges if a in on}
            if any(a in on and b == i for a, b in edges):
                break
            masks.append(sum(1 << j for j in on))
        else:
            for d in range(8):
                yield tuple(masks), d


def direct(rule, observations):
    return frozenset(d for d in range(8)
                     if all(response(rule, d, x) == y for x, y in observations))
