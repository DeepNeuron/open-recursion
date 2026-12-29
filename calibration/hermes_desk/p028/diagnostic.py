"""Post hoc audit of all route priorities for the final shared FL rule."""
from functools import lru_cache
from itertools import permutations
import json

from . import lab


def audit(rig, condition):
    m = lab.menu(rig, condition)

    @lru_cache(None)
    def choices(s):
        # Restrict the menu to surviving columns. Reuse the frozen interpreter
        # for numeric ties, but resolve them using each global letter order.
        reduced = {a: (fee, path, i, "".join(bits[k] for k in s))
                   for a, (fee, path, i, bits) in m.items()}
        _, checks = lab.compiler(reduced)("FL")
        return checks[0][2]

    def visit(s, rank):
        if len(s) == 1:
            return s[0]
        a = min(choices(s), key=rank.__getitem__)
        return (a, *(visit(c, rank) for c in lab.tree.split(m, s, a)))

    trees = {visit(lab.tree.root(m), {a: i for i, a in enumerate(order)})
             for order in permutations(m)}
    paths = [lab.exact.costs(m, t) for t in trees]
    spreads = [max(col) - min(col) for col in zip(*paths)]
    return dict(trees=len(trees), worst=sorted({max(row) for row in paths}), spreads=spreads)


if __name__ == "__main__":
    print(json.dumps({f"{k}_{c}": audit(k, c) for k in lab.HELD for c in lab.CONDITIONS},
                     indent=2))
