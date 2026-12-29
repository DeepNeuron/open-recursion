"""Separate state propagation and an explicit optimizer. No simulator imports."""
from collections import Counter


def propagate(f):
    # Key is terminal load, count of A and last visit. Each digit has mass 1/4.
    current = {(3, 0, ""): 1}
    for _ in range(6):
        following = Counter()
        for (q, count, _), mass in current.items():
            a = 2 + (q < 3) - (q > 3)
            following[f[q], count+1, "A"] += mass*a
            following[6-f[6-q], count, "B"] += mass*(4-a)
        current = following
    return current


def optimize(q, default, swap, price, sham, equal):
    """Assign physical buttons first, then maximize negative time."""
    actions = []
    for button in (0, 1):
        charged = button != swap
        target = "B" if (default == "B") ^ (charged and not sham) else "A"
        arrival = 4 if equal else {"A": 1+q, "B": 7-q}[target]
        fee = price if charged else 0
        actions.append((-(arrival+fee), -fee, button, target, 6-fee))
    return max(actions)[2:]


def sign(q, price):
    if 6-2*q > price:
        return "A"
    if 2*q-6 > price:
        return "B"
    return "?"
