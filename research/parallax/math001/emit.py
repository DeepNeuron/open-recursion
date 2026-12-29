"""Emit a closed Lean proof obligation for the nontrivial push/pop fixture."""
from butterfly import construct


def emit():
    w = {0: 0, 1: 2, 3: 4, 7: 0}
    kinds = set()
    out, steps = construct(3, w, audit=True, trace=lambda k, d: kinds.add(k))
    if not {"push", "pop", "collision"} <= kinds:
        raise RuntimeError("Fixture lost coverage")
    print("import Witness\nopen AaronsonAmbainis Butterfly Finset")
    print("abbrev V := Cube (Fin 3)")
    print(f"-- walk length {steps}, low bit first")
    print("def code (x : V) := (x 0).toNat + 2*(x 1).toNat + 4*(x 2).toNat")
    print("def g (x : V) : Bool := [0,1,3,7].contains (code x)")
    print("def wings (x : V) : Finset (Fin 3) := match code x with")
    for x, mask in w.items():
        print(f"  | {x} => {{" + ", ".join(str(i) for i in range(3) if mask >> i & 1) + "}")
    print("  | _ => ∅")
    for name, table in [("y", out), ("z", {b:a for a,b in out.items()})]:
        print(f"def {name} (x : V) : V := match code x with")
        for a, b in table.items():
            bits = ["true" if b >> i & 1 else "false" for i in range(3)]
            print(f"  | {a} => fun i => if i = 0 then {bits[0]} else if i = 1 then {bits[1]} else {bits[2]}")
        print("  | _ => x")
    print("""set_option maxHeartbeats 4000000
set_option maxRecDepth 8000
theorem verified : ValidTable g wings y z := by
  unfold ValidTable
  decide +kernel
theorem legalWings : ∀ x : Ones g, IsWing g x.1 (wings x.1) := by
  unfold IsWing
  decide +kernel
theorem concrete :
    ∃ τ : Equiv.Perm (Ones g), (∀ x : Ones g, (τ x).1 = y x.1) ∧
      (∀ x : Ones g, wings x.1 ⊆ diffSet x.1 (τ x).1) ∧
      ∀ j, (univ.filter fun x : Ones g => (τ x).1 j = x.1 j).card ≤ bdry g j :=
  tableSound g wings y z verified
#print axioms concrete
#print axioms legalWings""")


if __name__ == "__main__":
    emit()
