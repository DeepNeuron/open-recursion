"""Every transition is fixed. There is no reward field or parameter update."""
from itertools import product

PRICES = range(1, 7)
WORDS = tuple("".join(w) for w in product("AB", repeat=6))


def rules():
    return product(*(range(max(q-1, 0), min(q+1, 6)+1) for q in range(7)))


def step(f, q, visit):
    return f[q] if visit == "A" else 6-f[6-q]


def free_visit(q, digit):
    if digit < 2:
        return "AB"[digit]
    if q == 3:
        return "A" if digit == 2 else "B"
    return "A" if q < 3 else "B"


def trial(q, default, swap, price, sham=False, equal=False):
    """Two pulses and one wallet. Return physical button, outcome, balance."""
    if not 1 <= price <= 6:
        raise ValueError("toll outside the wallet")
    other = "B" if default == "A" else "A"
    route = [default, default if sham else other]
    remaining = [4 if equal else (1+q if r == "A" else 7-q) for r in route]
    remaining[1] += price
    # Simultaneous arrivals resolve to the free button.
    while all(remaining):
        remaining = [ticks-1 for ticks in remaining]
    paid = int(remaining[0] != 0)
    return paid ^ swap, route[paid], 6-price*paid
