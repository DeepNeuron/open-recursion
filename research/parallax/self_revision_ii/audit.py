"""Second calculation. Build channel-to-slot maps and test predictions directly."""
from functools import cache
from itertools import combinations, product


def nullity(equations):
    # Build a row basis from the right, using integer multiples throughout.
    basis = {}
    for row in equations:
        for k in (3, 2, 1, 0):
            if row[k] == 0:
                continue
            if k not in basis:
                basis[k] = row
                break
            prev = basis[k]
            row = tuple(a * prev[k] - b * row[k] for a, b in zip(row, prev))
    return 4 - len(basis)


def placements():
    return [u for u in product(range(4), repeat=4) if len(set(u)) == 4]


def slot_names(u):
    return tuple(u.index(j) for j in range(4))


def rows(u):
    readings = (11, 11, 19, 21)
    return tuple(readings[j] - base for j, base in zip(u, (10, 10, 20, 22)))


def predicted(v, u):
    # Put the coefficient of each named channel into its assigned slot.
    decoder = [0] * 4
    for i, j in enumerate(u):
        decoder[j] = v[i]
    a, b, c, d = v
    x, y, z, t = decoder
    return 10*a + 10*b + 20*c + 22*d == 11*x + 11*y + 19*z + 21*t, tuple(decoder)


def check_all(model):
    worlds = placements()
    weights = list(product(range(-1, 2), repeat=4))
    evaluations = {u: [predicted(v, u) for v in weights] for u in worlds}
    unit = [tuple(int(i == j) for j in range(4)) for i in range(4)]
    seen = set()
    for n in range(1, 5):
        for group in combinations(worlds, n):
            family = tuple(sorted(map(slot_names, group)))
            seen.add(family)
            truth = list(map(rows, group))
            same = {tuple(a - b for a, b in zip(unit[i], unit[j]))
                    for p in family[1:] for i, j in zip(family[0], p) if i != j}
            expected = nullity(truth), nullity(same), nullity(truth + list(same))
            assert model.dimensions(family) == expected, family
            valid, reusable = set(), set()
            for v, entries in zip(weights, zip(*(evaluations[u] for u in group))):
                if all(e[0] for e in entries):
                    valid.add(v)
                if len({e[1] for e in entries}) == 1:
                    reusable.add(v)
            assert model.members(family) == (valid, reusable, valid & reusable), family
    assert len(seen) == 12950 and seen == set(model.families())
    return len(seen) * len(weights)


def panels(reuse):
    # Each signature records the true small forms and optionally their decoders.
    # A separating witness proves failure. A successful panel is checked again
    # on the full rational space using the row equations below.
    paired = [u for u in placements() if u[0] < 2 and u[1] < 2]

    @cache
    def signature(u):
        return {v: d if reuse else True for v in product(range(-1, 2), repeat=4)
                for ok, d in [predicted(v, u)] if ok}

    def adequate(panel):
        for u, v in combinations(paired, 2):
            if any(u[i] != v[i] for i in panel):
                continue
            if signature(u) != signature(v):
                return False
            assert rows(u) == rows(v)
            if reuse:
                assert u == v
        return True

    for n in range(5):
        winners = [''.join("ABCD"[i] for i in panel)
                   for panel in combinations(range(4), n) if adequate(panel)]
        if winners:
            return winners


if __name__ == "__main__":
    import survival
    print(check_all(survival), "family and weight combinations agree")
    print("Minimum fixed panels", panels(False), panels(True))
