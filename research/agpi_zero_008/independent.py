"""Same-author check. No imports from the goal-table replay or optimizer."""
import json
from itertools import product, combinations
from collections import Counter
from math import prod
from pathlib import Path

states = list(product((0,1), repeat=4))


def rows(mask):
    return [s for i,s in enumerate(states) if (mask // 2**i) % 2]


def splits(group):
    # A single read partitions the rows into two buckets, labels unordered.
    # Distinct partitions each give exactly two complementary questions.
    return {tuple(x != col[0] for x in col)
            for col in zip(*[(0,)+w for w in group])}


def aligned(group):
    cuts = splits(group)
    return all(tuple(x != y for x,y in zip(a,b)) in cuts
               for a,b in combinations(cuts,2))


def check():
    d = json.loads(Path(__file__).with_name("report.json").read_text())
    eligible, universal = Counter(), Counter()
    # A closed set of <=5 normalized columns has size 1,2 or 4.
    # Two generators can distinguish at most four words. See README.
    for k in range(1,5):
        for group in combinations(states,k):
            if aligned(group):
                eligible[str(k)] += 1
                assert len(splits(group)) <= 4
            if len(splits(group))*2 == 2**k:
                universal[str(k)] += 1
    assert d["alignment"] == eligible and d["universal"] == universal
    for n,(score,cells) in d["frontier"].items():
        assert len(cells) == int(n)
        assert sorted(w for c in cells for w in rows(c)) == states
        assert all(aligned(rows(c)) for c in cells)
        assert score == prod(2*len(splits(rows(c))) for c in cells)
        assert score == min(8**int(n),2**16)
    for key in ("old","temporary","broad","early"):
        a = d[key]
        groups = [rows(c) for c in a["cells"]]
        assert sorted(w for g in groups for w in g) == states
        assert all(aligned(g) for g in groups)
        counts = [2*len(splits(g)) for g in groups]
        assert a["covered"] == prod(counts)
        assert a["tested"] == 16*prod(counts)
        assert a["alignments"] == 10
        assert a["reversed_errors"] == sum(
            len(g)*(v-2)*(prod(counts)//v) for g,v in zip(groups,counts))
    assert all(len(rows(c)) == 4 and all(sum(col) in (0,2,4)
               for col in zip(*rows(c))) for c in d["old"]["cells"])
    assert d["surprise"] == []
    assert d["late_options"] == {str(i):[i,4+i%2] for i in range(4)}
    print("Subset counts, frontier certificates, timing and reversed readings verified.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    check()
