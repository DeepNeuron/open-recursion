"""Post-registration ablation. What does the order add beyond a final graph?"""
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
import json


def normalize(word):
    names = {}
    return tuple(names.setdefault(c, len(names)) for c in word)


def graph(word):
    """Weighted directed adjacency plus start and end, up to vertex relabeling."""
    edges = tuple(zip(word, word[1:]))
    return min((p[word[0]], p[word[-1]], tuple(sorted((p[i], p[j]) for i, j in edges)))
               for p in permutations(range(4)))


def pairs(word):
    return frozenset((i, j) for i, j in permutations(range(8), 2)
                     if i < j and word[i] == word[j])


def motifs(word):
    links = sorted(pairs(word))
    nested = sum(a < b < c < d for a, d in links for b, c in links)
    crossed = sum(a < b < c < d for a, c in links for b, d in links)
    return nested, crossed


def compare():
    words = sorted({normalize(w) for w in permutations('aabbccdd')})
    links = {w: pairs(w) for w in words}
    output = {}
    for name, summary in [('inventory', lambda w: tuple(sorted(w))),
                          ('motif_counts', motifs), ('final_graph', graph),
                          ('ordered', lambda w: w)]:
        labels = {w: summary(w) for w in words}
        null, copy = Counter(), Counter()
        for x, y in product(words, repeat=2):
            key = labels[x], labels[y]
            null[key] += 4
            copy[key] += 7 * len(links[x] & links[y])
        assert null.total() == copy.total() == 44100
        best = sum(max(null[k], copy[k]) for k in null)
        output[name] = dict(classes=len(set(labels.values())),
                            accuracy=str(Fraction(best, 2 * null.total())))
    return output


if __name__ == '__main__':
    print(json.dumps(compare(), indent=2))
