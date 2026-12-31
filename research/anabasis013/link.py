"""Emit Lean checks for the frozen calibrations and their generated languages."""
import json
import reader
import replay


def literal(bits):
    return "["+", ".join("true" if x else "false" for x in bits)+"]"


def main():
    print("""import Closure
open Revision
def word (j : Bool) (slots : List Nat) (masks : List Nat) :=
  masks.map fun m => fold j slots (fun i => m.testBit i)
""")
    records = json.loads((replay.HERE / "frozen.json").read_text())
    for rule, table in replay.frozen().items():
        j = "true" if rule == "union" else "false"
        for pair, case in zip((3, 5, 6), records[rule], strict=True):
            t = "⟨"+literal(case["table"])[1:-1]+"⟩"
            print(f'example : {case["probe"]} = {pair} ∧ {t} = found {j} := by decide')
        for n in (3, 4):
            words = reader.language(n, table)
            if len(words) != 2**n:
                raise ValueError("incomplete language")
            for w in sorted(words):
                slots = [i for i in range(n) if w[1 << i]]
                print(f"example : word {j} {slots} (List.range {1<<n}) = {literal(w)} := by decide")
    for name in ("oldFails unaryFails classify twoFits oneProbe minimal noEarlyChoice "
                 "saturation cancellation associative arityBoundary express inactive "
                 "isolated separate parityCongr recoverParity oldVerdict shortcut lossy "
                 "exchange quiet preserve decomposes determined").split():
        print("#print axioms Revision."+name)


if __name__ == "__main__":
    main()
