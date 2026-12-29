"""Emit only finite inputs for a separate Lean computation, never new telemetry."""
from .history import events, lab, leaves, repair, devices


def mask(errors):
    return sum(1 << k for k in errors)


def emit():
    print("import Std\nnamespace Revision")
    print("""def unpack (s : String) : List (Nat × Nat) :=
  (s.splitOn " ").map fun word =>
    let n := word.toNat!
    (n / 128, n % 128)
def panels : List (List (Nat × Nat)) := [""")
    panels = []
    for i in range(len(lab.LAYOUTS)):
        table = []
        for code in lab.CODES:
            f = lab.failures(i, code)
            table.append((mask(f), 1 << lab.witness(i, code, ()) if f else 0))
        panels.append('unpack "' + ' '.join(str(f * 128 + w) for f,w in table) + '"')
    print(",\n".join(panels) + "]")
    for arm in repair.ARMS:
        print(f"def {arm} : List (Nat × Nat × Nat × Nat × Nat) := ", end="")
        print([(1 << r["witness"], *map(mask, r["errors"]))
               for r in events() if r["arm"] == arm])
    print("def mappings : List (Nat × List Nat) := ", end="")
    print([(devices.KEYS.index(r["answer"]), [devices.KEYS.index(k) for k in r["live"]])
           for r in leaves()])
    print("end Revision")


if __name__ == "__main__":
    emit()
