"""Generate the single-fault family and challenge pairwise and unconditional tests."""
from itertools import combinations
import json

from .checker import Model


def family(n):
    names = [str(i) for i in range(n)]
    return Model(names, [[w, [w]] for w in names],
                 [[f"{c} tests {t}", [c], [t]] for c in names for t in names], [])


def check(n):
    m = family(n)
    full = sorted(m.worlds)
    ambiguous = m.minimal_obstructions()
    if ambiguous != [m.worlds] or m.plan()["exact"]:
        raise AssertionError("expected the whole set to be the unique obstruction")
    # Ignore prerequisites: even single-world membership tests appear available.
    ungated = Model(full, [[w, [w]] for w in full],
                    [[p, [], sorted(yes)] for p, (_, yes) in m.probes.items()], [])
    if not ungated.plan()["exact"]:
        raise AssertionError("ungated control should solve")
    # Every nonconstant binary question licenses a complete contingent plan.
    splits = 0
    for size in range(1, n):
        for yes in combinations(full, size):
            with_bit = Model(full, [[w, [w]] for w in full],
                             [[p, sorted(needs), sorted(pos)] for p, (needs, pos) in m.probes.items()],
                             [["independent", list(yes)]])
            if not with_bit.plan(["independent"])["exact"]:
                raise AssertionError(f"failed for {n}, {yes}")
            splits += 1
    return {"worlds": n, "smallest_obstruction": len(ambiguous[0]),
            "solved_without_prerequisites": True, "successful_nonconstant_bits": splits}


if __name__ == "__main__":
    print(json.dumps([check(n) for n in range(2, 9)], indent=2))
