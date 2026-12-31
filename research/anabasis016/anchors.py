"""Choose anchors from geometry alone. Bit i-1 names site i (1..7)."""
import json
from itertools import combinations


def subsets(mask):
    """Submasks in ascending numeric order, including 0 and mask."""
    part = 0
    while True:
        yield part
        if part == mask:
            return
        part = (part - mask) & mask


def links(domain):
    sites = [i for i in range(1, 8) if domain & (1 << (i - 1))]
    return [(1 << (i - 1)) | (1 << (j - 1))
            for i, j in combinations(sites, 2) if (i ^ j).bit_count() == 1]


def boundary(edges, changed):
    return sum((pair & changed).bit_count() == 1 for pair in edges)


def weakest(domain, keep):
    """Return a smallest exposed boundary and a witnessing set, or no omission."""
    edges = links(domain)
    return min(((boundary(edges, s), s) for s in subsets(domain ^ keep) if s),
               default=None)


def plan(domain):
    order = list(subsets(domain))
    cuts = [weakest(domain, k) for k in order]
    # '*' means no possible change. Every finite minimum is at most three.
    code = ''.join('*' if c is None else str(c[0]) for c in cuts)
    choices = []
    for budget in range(4):
        choices.append(min((k for k, c in zip(order, cuts, strict=True)
                            if c is None or c[0] > budget),
                           key=lambda k: (k.bit_count(), k)))
    return dict(margins=code, keep=choices)


if __name__ == "__main__":
    print(json.dumps([plan(d) for d in range(1, 128)], separators=(',', ':')))
