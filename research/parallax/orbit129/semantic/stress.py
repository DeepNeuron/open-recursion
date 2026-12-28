"""Supplemental census of input supports only. No additional proofs or extraction."""
from collections import Counter
from itertools import combinations
from .compare_support import PERMS, V, image, parallax_key, support, tight_solutions
from .replay import require


def matchings(vertices):
    if not vertices:
        yield ()
        return
    for other in vertices[1:]:
        rest = vertices[1:].replace(other, '')
        for m in matchings(rest):
            yield (vertices[0] + other,) + m


def census():
    blocks = list(matchings(V))
    supports = Counter(s for t in combinations(blocks, 3)
                       if len(s := support(t)) == 9)
    classes, summary = {}, Counter()
    for s, count in supports.items():
        key = parallax_key(s)
        direct = min(tuple(sorted(image(s, p))) for p in PERMS)
        n = len(tight_solutions(s))
        require(classes.setdefault(key, (direct, n)) == (direct, n), 'merged classes')
        summary[n, count] += 1
    require(len(blocks) == 15 and len(classes) == len(set(classes.values())) == 2,
            'unexpected partition')
    require(summary == {(3, 2): 10, (1, 1): 60}, 'wrong census')
    print('Matchings, triples, supports, classes:', len(blocks), sum(supports.values()),
          len(supports), len(classes))
    print('Supports by (tight assignments, decompositions):', summary)


if __name__ == '__main__':
    census()
