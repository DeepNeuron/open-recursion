"""Synthetic public receipts in integer cents. No service or real transaction."""

from itertools import combinations

from .audit import Case, audit

FIELDS = ("fee", "discount", "total")
# Labels come from the itemized contract, independently of the selected fields.
RECEIPTS = (
    ("correct", True, (500, -500, 10000)),
    ("fee omitted", False, (0, -500, 9500)),
    ("discount omitted", False, (500, 0, 10500)),
    ("both omitted", False, (0, 0, 10000)),
    ("wrong total", False, (500, -500, 9999)),
    ("fee omitted, total unchanged", False, (0, -500, 10000)),
    ("discount omitted, total unchanged", False, (500, 0, 10000)),
)


def project(fields, records=RECEIPTS):
    indices = tuple(FIELDS.index(f) for f in fields)
    return audit(
        Case(name, label, frozenset({tuple(values[i] for i in indices)}))
        for name, label, values in records
    )


def minimal_views(records):
    """Return all inclusion-minimal field sets that distinguish the named cases."""
    found = []
    for size in range(1, len(FIELDS) + 1):
        for fields in combinations(FIELDS, size):
            if any(set(view) <= set(fields) for view in found):
                continue
            if project(fields, records).separable:
                found.append(fields)
    return found


if __name__ == "__main__":
    for n in (3, 4, 7):
        print(f"{n} cases, total alone: {project(('total',), RECEIPTS[:n]).classify((10000,))}")
        print("minimal views:", minimal_views(RECEIPTS[:n]))
