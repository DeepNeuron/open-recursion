"""Lean recomputes the reviewer masks, then checks every selected subset."""
from . import keep, score


def encode(rows):
    return [2*x+b for x, b in rows]


def main():
    mono, parity, _ = score.families(3)
    words = mono+parity
    cols = [sum(1 << i for i, w in enumerate(words) if (w >> (r//2) & 1) == r % 2)
            for r in range(16)]
    print("import Foresight\nimport Cancellation\nimport Certificates\nopen Foresight")
    print("set_option maxRecDepth 8000\nset_option maxHeartbeats 3000000")
    print(f"def reviewers : List Nat := {words}")
    print(f"def cols : List Nat := {cols}")
    print("theorem tables : words = reviewers := by decide")
    print("theorem masks : (List.range 16).map (column reviewers) = cols := by decide")
    print("def m : Nat := 2^19-1\ndef p : Nat := 2^27-2^19\ndef both : Nat := 2^27-1")
    print("theorem premium : optimum cols m [6,11,13,15] [6,11,13] = true ∧ "
          "optimum cols p [6,11,13,15] [6,11,15] = true ∧ "
          "optimum cols both [6,11,13,15] [6,11,13,15] = true := by decide")
    for rows in keep.panel():
        if all(score.support(3, rows)):
            print(f"example : optimum cols both {encode(rows)} {encode(keep.keep(rows))} = true := by decide")
    for name in ("monotoneCriterion indispensable unrestricted codeCriterion spanSound "
                 "foldAttach realize noPulseDeletion tables masks premium").split():
        print(f"#print axioms {name}")


if __name__ == "__main__":
    main()
