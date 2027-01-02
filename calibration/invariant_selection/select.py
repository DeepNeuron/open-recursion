"""Find inclusion-minimal preservation sets for a small, explicit failure table."""

from dataclasses import dataclass

Names = frozenset[str]


@dataclass(frozen=True)
class Selection:
    required: Names
    bases: frozenset[Names]
    uncovered: Names

    @property
    def forced(self) -> Names | None:
        """Additional invariants common to every solution, if any."""
        return frozenset.intersection(*self.bases) - self.required if self.bases else None


def _names(values: Names) -> Names:
    if not isinstance(values, frozenset):
        raise TypeError("expected a frozenset of names")
    if any(not isinstance(s, str) or not s.strip() for s in values):
        raise ValueError("names must be nonempty strings")
    return values


def select(candidates: Names, required: Names, failures: dict[str, Names]) -> Selection:
    """Each named failure lists the candidate properties that fail in that case.

    A plan excludes a failure by preserving at least one listed property.
    Required properties always stay. Runtime and output can be exponential.
    """
    if not _names(required) <= _names(candidates):
        raise ValueError("unknown requirement")
    if not failures:
        raise ValueError("supply at least one modeled failure")
    _names(frozenset(failures))
    for lost in failures.values():
        if not _names(lost) <= candidates:
            raise ValueError("unknown property in a failure")
    uncovered = frozenset(key for key, lost in failures.items() if not lost)
    if uncovered:
        return Selection(required, frozenset(), uncovered)

    # Extend only the plans that miss the new row. A strict superset of
    # another survivor can never lead to a new minimal solution.
    bases = {required}
    for lost in failures.values():
        extended = set()
        for plan in bases:
            if plan & lost:
                extended.add(plan)
            else:
                extended.update(plan | {p} for p in lost)
        bases = {s for s in extended if not any(t < s for t in extended)}
    return Selection(required, frozenset(bases), uncovered)


if __name__ == "__main__":
    properties = frozenset({"file name", "exact ID", "source order", "projection"})
    promises = frozenset({"file name"})
    cases = {
        "lost leading zeros": frozenset({"exact ID"}),
        "positional export after reorder": frozenset({"source order", "projection"}),
    }
    result = select(properties, promises, cases)
    for basis in sorted(map(sorted, result.bases)):
        print("Preserve", ", ".join(basis))
