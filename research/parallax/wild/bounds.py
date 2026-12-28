"""Post hoc. What if each pair could assign the call to either seat per case?"""
from itertools import combinations, product

from .score import KEYS, SEAT_IDS, bits


def outcomes(data, seat, key):
    # Index by direct, call. Do not substitute outcomes from the other menus.
    pair = [data[seat, key, m] for m in (0, 4)]
    if pair[0][0] == pair[1][0]:
        raise ValueError("missing treatment")
    return tuple(int(row[1] == KEYS[key][2]) for row in sorted(pair))


def sweep(data):
    table = [[outcomes(data, i, k) for k in KEYS] for i in SEAT_IDS]
    for seat in table:
        print("".join(bits(pair) for pair in seat))
    for i, j in combinations(SEAT_IDS, 2):
        best = balanced = shared = total_ties = exact = 0
        for choices in product((0, 1), repeat=10):
            a = [pair[d] for pair, d in zip(table[i], choices, strict=True)]
            b = [pair[1-d] for pair, d in zip(table[j], choices, strict=True)]
            ties = sum(x == y for x, y in zip(a, b, strict=True))
            best = max(best, ties)
            if sum(choices) == 5:
                balanced = max(balanced, ties)
            shared = max(shared, sum(x*y for x, y in zip(a, b, strict=True)))
            total_ties += sum(a) == sum(b)
            exact += a == b
        print(f"{i}{j}", best, balanced, shared, total_ties, exact)


if __name__ == "__main__":
    from .score import read
    sweep(read())
