"""Exploratory. Is one damaged calibration link identifiable without an oracle?"""
from itertools import combinations
import json

if __package__:
    from .audit import audit, calibration
    from .discover import discover, encode, nullspace
else:
    from audit import audit, calibration
    from discover import discover, encode, nullspace


def diagnose(pairs):
    """Remove one row at a time. Never choose between tied explanations."""
    rank = discover(pairs)[0]
    suspects = []
    for j in range(len(pairs)):
        subset = pairs[:j] + pairs[j+1:]
        if discover(subset)[0] < rank:
            suspects.append(j)
    return suspects


def min_weight(rows):
    """Smallest positive number of broken links in one linear residual block.

    General position is unnecessary. A maximal proper flat is spanned by
    d-1 independent rows when the block has column rank d. Test their normals.
    """
    d = len(rows[0])
    assert nullspace(rows, d)[0] == d
    normals = set()
    for group in combinations(rows, d-1):
        rank, vectors = nullspace(group, d)
        if rank == d-1:
            normals.add(vectors[0])
    def weight(v):
        return sum(sum(x*y for x, y in zip(r, v)) != 0 for r in rows)
    return min((weight(v), v) for v in normals)


def experiment():
    clean = list(calibration())
    bad = ((0, 0, 0), (0, 1, 2))
    outcomes = {}
    for count in (0, 1, 2):
        data = clean.copy()
        data[17:17] = [bad]*count
        indices = diagnose(data)
        rank, basis = discover(data)
        row = dict(rank=rank, suspects=indices, codes=audit(lambda x: encode(basis, x))['codes'])
        if len(indices) == 1:
            removed = data.pop(indices[0])
            restored = discover(data)[1]
            row.update(removed=removed, repaired=audit(lambda x: encode(restored, x)))
        outcomes[str(count)] = row
    # Under common shift, differences of quadratic features are affine in the
    # source triple. Under reflection they are homogeneous linear. Bound each
    # nonzero block separately, then witness tightness in the original family.
    rows = [a for a, _ in calibration(mirror=False)]
    outcomes['affine'] = min_weight([(*a, 1) for a in rows])
    outcomes['linear'] = min_weight(rows)
    witness = (1, -1, 0, 0, 0, 0, 0, 0, 0)
    outcomes['witness_violations'] = sum(
        encode([witness], a) != encode([witness], b) for a, b in clean)
    return outcomes


if __name__ == '__main__':
    print(json.dumps(experiment(), indent=2))
