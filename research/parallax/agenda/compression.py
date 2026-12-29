"""Supplementary exhaustive check on three cells, including equivalences."""
from itertools import permutations, product

cells = range(3)
sets = [{x for x in cells if mask >> x & 1} for mask in range(8)]
arcs = list(permutations(cells, 2))


def census():
    orders = useful = certificates = 0
    for flags in product([False, True], repeat=len(arcs)):
        rel = {(x, x) for x in cells} | {a for a, f in zip(arcs, flags) if f}
        if any((x, z) not in rel for x, y in rel for u, z in rel if y == u):
            continue
        orders += 1
        possible = [s for s in sets if s and all(y in s for x, y in rel if x in s)]
        for checked in sets:
            direct = all(checked & s for s in possible)
            proxy = all(any((x, y) in rel for y in checked) for x in cells)
            if direct != proxy:
                raise AssertionError((rel, checked))
            certificates += direct
            useful += direct and len(checked) < 3
    return orders, orders * len(sets), certificates, useful


if __name__ == '__main__':
    print('preorders, panels, sufficient, sufficient proper subsets:', *census())
