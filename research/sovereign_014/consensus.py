"""Find every minimum deletion repair up to a budget and a fixed rank."""
import json
from random import Random

if __package__:
    from .audit import audit, calibration
    from .discover import discover, encode
else:
    from audit import audit, calibration
    from discover import discover, encode


def repair(data, rank, budget):
    """Any feasible deletion hits every independent (rank+1)-subset."""
    fringe = {frozenset()}
    for _ in range(budget+1):
        next_level, solutions = set(), []
        for deleted in sorted(fringe, key=lambda x: sorted(x)):
            independent = []
            for j in range(len(data)):
                if j in deleted:
                    continue
                indices = independent + [j]
                size, _ = discover([data[k] for k in indices])
                if size == len(indices):
                    independent.append(j)
                if len(independent) > rank:
                    next_level.update(deleted | {k} for k in independent)
                    break
            else:
                solutions.append(sorted(deleted))
        if solutions:
            return solutions
        fringe = next_level
    return []


def replay():
    rows = []
    for name, bad in [
        ('copy', [((0, 0, 0), (0, 1, 2))]*2),
        ('distinct', [((0, 0, 0), (0, 1, 2)), ((0, 1, 1), (0, 1, 0))]),
        ('beyond budget', [((0, 0, 0), (0, 1, 2))]*3),
    ]:
        data = list(calibration())[len(bad):] + bad
        Random(14).shuffle(data)
        candidates = repair(data, 6, 2)
        row = dict(name=name, candidates=candidates)
        if len(candidates) == 1:
            basis = discover([p for j, p in enumerate(data) if j not in candidates[0]])[1]
            row['after'] = audit(lambda x: encode(basis, x))
        rows.append(row)
    return rows


if __name__ == '__main__':
    print(json.dumps(replay(), indent=2))
