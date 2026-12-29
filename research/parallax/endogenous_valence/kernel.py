"""Build 12 small Lean modules to bound peak kernel memory, then import all proofs."""
from itertools import product
from pathlib import Path
import sys

# Proposed subcounts, in lexicographic order. Lean checks each from scratch.
CLAIMS = (
    6017017, 17017017, 2006015, 6006015, 1006009, 6006009,
    5014017, 6014017, 1005015, 2005015, 1006009, 2006009,
    4013016, 6013016, 2002015, 2002015, 1005, 1001005,
    2017017, 12017017, 2006015, 6006015, 6009, 4006009,
    14017, 14017, 5015, 5015, 6009, 6009,
    13016, 13016, 2015, 2015, 1005, 1005,
)
KEYS = list(product((0, 1), (0, 1, 2), (1, 2, 3), (5, 6)))


def emit(folder):
    imports, names = [], []
    for i, (key, claim) in enumerate(zip(KEYS, CLAIMS, strict=True)):
        module = f"Block{i//3}"
        if i % 3 == 0:
            imports.append("import " + module)
            lines = ["import Count", "namespace Count", "set_option maxRecDepth 8000",
                     "set_option maxHeartbeats 4000000"]
        args = " ".join(map(str, key))
        names.append(f"b{i}")
        lines.append(f"theorem b{i} : block {args} = {claim} := by decide +kernel")
        if i % 3 == 2:
            (folder / f"{module}.lean").write_text("\n".join(lines + ["end Count", ""]))
    args = [f"    (b{i} : part {' '.join(map(str,key))} = {claim})"
            for i, (key, claim) in enumerate(zip(KEYS, CLAIMS, strict=True))]
    final = imports + ["namespace Count", "set_option maxHeartbeats 2000000",
                       "theorem combine (part : Nat → Nat → Nat → Nat → Nat)"] + args + [
                       "    : total part = 96280472 := by",
                       "  simp only [total, List.map_cons, List.map_nil, List.sum_cons,",
                       "    List.sum_nil, " + ", ".join(names) + "]",
                       "  rfl", "theorem tally : total block = 96280472 :=",
                       "  combine block " + " ".join(names),
                       "#print axioms tally", "end Count"]
    (folder / "Tally.lean").write_text("\n".join(final) + "\n")


if __name__ == "__main__":
    emit(Path(sys.argv[1]))
