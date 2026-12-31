"""Separate set-based audit. No imports from the protocol or primary scorer."""
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path


def structural_cells():
    # Generate affine two-bit families. All three nonconstant column types
    # must be available, up to complement. Include every nonempty subset.
    big = set()
    for labels in product(range(4), repeat=4):
        if not {1, 2, 3}.issubset(labels):
            continue
        for offset in range(16):
            rows = set()
            for a,b in product(range(2),repeat=2):
                codes = [0,a,b,(a+b)%2]
                rows.add(offset ^ int("".join(str(codes[i]) for i in labels),2))
            big.add(frozenset(rows))
    subsets = {part for rows in big for k in range(1,5)
               for part in combinations(sorted(rows),k)}
    # Every two profiles differ on some camera. A single check distinguishes
    # them even when they have no extension to a four-profile cell.
    subsets.update(combinations(range(16), 2))
    # Exact cover search, always fixing the first uncovered profile.
    def cover(todo):
        if not todo:
            return 1
        return sum(cover(todo-s) for s in big if min(todo) in s and s <= todo)
    return dict(sizes=dict(Counter(str(len(x)) for x in subsets)),
                max_cells=sorted(sum(2**v for v in s) for s in big),
                four_cell_covers=cover(set(range(16))))


def audit():
    d = json.loads(Path(__file__).with_name("report.json").read_text())
    assert d["cells"] == structural_cells()
    edges = list(combinations(range(5),2))
    cuts = [{e for e in edges if len(set(e)&set(group)) == 1}
            for k in range(1,5) for group in combinations(range(1,5),k)]
    masks = []
    sizes = {}
    for k in range(11):
        valid = [s for s in combinations(edges,k) if min(len(set(s)&c) for c in cuts) >= 3]
        sizes[str(k)] = len(valid)
        masks += [sum(2**edges.index(e) for e in s) for s in valid]
    assert d["deletion"] == dict(counts=sizes, safe_masks=sorted(masks))
    a = d["attacks"]
    assert a["erased_01_02"] == [[1,0,0,0,0,0,0,0]]*2
    assert a["double_fault"] == [[1,1,0,0,0,0,0,0,0,0]]*2
    assert a["outcome_only_errors"] == 16*11*10 and a["full_current_errors"] == 0
    assert a["action_and_fault_profiles"] == 16*11
    assert a["independent_reset_errors"]*2 == a["independent_reset_trials"] == 10240
    assert d["per_profile"] == [22]*16
    assert d["codes"] == [
        dict(states=16,errors=0,reads={"0":3520}),
        dict(states=4,errors=0,reads={"0":352,"1":3168}),
        dict(states=1,errors=0,reads={"1":1408,"2":2112})]
    print("Independent constructions agree on cells, covers, retention masks and controls.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    audit()
