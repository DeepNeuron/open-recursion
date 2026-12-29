"""Exact replay tables and column selection. Small explicit inputs only."""
from fractions import Fraction as Q


def replay(spectrum, policy):
    """Raw hierarchy. Labels are one-hot bit masks. Lists are masks.

    For each first label i, policy[i] names a fixed candidate list. Row b
    includes exactly the trials selecting b. Column c tests list c against
    those same trials. Entries are unconditional probabilities.
    """
    if any(not isinstance(mask, int) or mask < 0 for mask in spectrum):
        raise ValueError("invalid mask")
    lists = sorted(set(policy.values()))
    if any(not isinstance(b, int) or b < 0 for b in lists):
        raise ValueError("invalid controller list")
    weights = {s: Q(v)**2 for s, v in spectrum.items() if s and v}
    total = sum(weights.values())
    if not total:
        raise ValueError("constant spectrum")
    table = [[Q(0) for _ in lists] for _ in lists]
    row = {b: i for i, b in enumerate(lists)}
    for s, weight in weights.items():
        share = weight / (total * s.bit_count())
        remaining = s
        while remaining:
            bit = remaining & -remaining
            remaining ^= bit
            if bit not in policy:
                raise ValueError("missing first label")
            values = table[row[policy[bit]]]
            for j, c in enumerate(lists):
                if not (bit & c) and c & s:
                    values[j] += share
    return lists, table


def _coordinates(columns, target):
    """Solve for target in independent columns. None means outside their span."""
    rows = [list(row) for row in zip(*columns, target)]
    for j in range(len(columns)):
        pivot = next((i for i in range(j, len(rows)) if rows[i][j]), None)
        if pivot is None:
            raise ValueError("dependent basis")
        rows[j], rows[pivot] = rows[pivot], rows[j]
        rows[j] = [x / rows[j][j] for x in rows[j]]
        for i, row in enumerate(rows):
            if i != j and row[j]:
                rows[i] = [x-row[j]*y for x, y in zip(row, rows[j])]
    if any(row[-1] for row in rows[len(columns):]):
        return None
    return [row[-1] for row in rows[:len(columns)]]


def compress(table):
    """Return column indices, signed reconstruction rows, and a fixed winner.

    Start with a spanning basis. Replacing one basis element by a column
    with a coordinate of modulus above one strictly increases volume.
    """
    n = len(table)
    if n == 0 or any(len(row) != n for row in table):
        raise ValueError("expected a nonempty square table")
    cols = [tuple(map(Q, col)) for col in zip(*table)]
    if any(x < 0 for col in cols for x in col):
        raise ValueError("negative replay mass")
    basis = []
    for i, col in enumerate(cols):
        if _coordinates([cols[k] for k in basis], col) is None:
            basis.append(i)
    while True:
        vectors = [cols[k] for k in basis]
        coeff = [_coordinates(vectors, col) for col in cols]
        move = next(((j, i) for i, xs in enumerate(coeff)
                     for j, x in enumerate(xs) if abs(x) > 1), None)
        if move is None:
            best = max(basis, key=lambda k: sum(cols[k]), default=None)
            return basis, coeff, best
        j, i = move
        basis[j] = i


def menu_value(table, slots):
    """Cross-table success if each row may choose its best of the slots."""
    return sum(max((row[j] for j in slots), default=0) for row in table)
