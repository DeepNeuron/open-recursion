"""Exploratory four-bit stress test. Stop at the first two-step miss."""
from random import Random
if __package__:
    from . import synthesis as s
else:
    import synthesis as s


def run():
    rng = Random(3106)
    bases = list(s.bases(4))
    for trial in range(1, 25):
        table = tuple(rng.choices((-1, 1), k=16))
        path = s.synthesize(table, depth=2, compound=True)
        best = s.best(s.transform(table), bases)
        if path[-1]['score'] < best['score']:
            deeper = s.synthesize(table, depth=3, compound=True)
            return trial, table, path, best, deeper
    return None


if __name__ == '__main__':
    print(run())
