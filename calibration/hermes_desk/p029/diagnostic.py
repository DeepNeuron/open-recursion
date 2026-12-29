"""Post hoc ceiling outside the agents' grammar. Never sent to a model."""
from . import lab


def canonical_order(probes):
    """Minimize a serialization of priced routes, discarding displayed check order."""
    def code(cols):
        return sorted((price, tuple(bits[i] for i in cols)) for price, bits in probes)

    first, second, *_ = sorted(lab.COLUMNS, key=code)
    if code(first) == code(second):
        raise ValueError("Ambiguous physical order")
    return first


def audit(k, c):
    m = lab.menu(k, c)
    cols = canonical_order([(price, bits) for price, _, _, bits in m.values()])
    bills, _, best = lab.catalogue(k, c)
    opt = lab.candidates(k, c, "WT")

    def rank(i):
        return tuple(bills[i][j] for j in cols)

    target = min(map(rank, opt))
    pool = tuple(i for i in opt if rank(i) == target)
    counts, _ = lab.resolve(k, pool)
    vectors = {bills[i] for i in counts}
    if len(vectors) != 1 or any((max(v), sum(v)) != best for v in vectors):
        raise ValueError("Unstable or inefficient canonical tie break")
    return cols, vectors.pop()


if __name__ == "__main__":
    for rig in lab.HELD:
        for tariff in lab.TARIFFS:
            print(rig, tariff, *audit(rig, tariff))
