import Std

namespace MultiCut

-- Index the producer classes by their occurrence at the left output.
-- The right output then has one of six assignments, in panel order.
def arm (k : Fin 6) (i : Fin 3) : Fin 3 :=
  match k.val with
  | 0 => i
  | 1 => if i = 0 then 0 else if i = 1 then 2 else 1
  | 2 => if i = 0 then 1 else if i = 1 then 0 else 2
  | 3 => if i = 0 then 1 else if i = 1 then 2 else 0
  | 4 => if i = 0 then 2 else if i = 1 then 0 else 1
  | _ => if i = 0 then 2 else if i = 1 then 1 else 0

theorem sameLocal : ∀ k : Fin 6, ∀ i j : Fin 3,
    (arm k i = arm k j ↔ i = j) := by decide

theorem completeOverlap : ∀ k : Fin 6, ∀ i : Fin 3, i = arm k 0 ∨ i = arm k 1 ∨ i = arm k 2 := by decide

theorem cross_iff : ∀ k l : Fin 6,
    (∀ i j : Fin 3, i = arm k j ↔ i = arm l j) ↔ k = l := by decide

def bits (k : Fin 6) : Bool × Bool × Bool :=
  (k.val.testBit 2, k.val.testBit 1, k.val.testBit 0)

theorem threeEnough : ∀ k l : Fin 6, bits k = bits l → k = l := by decide

set_option maxHeartbeats 2000000 in
set_option maxRecDepth 4096 in
private theorem pigeon : ∀ a b c d e : Fin 4,
    a = b ∨ a = c ∨ a = d ∨ a = e ∨ b = c ∨ b = d ∨ b = e ∨
    c = d ∨ c = e ∨ d = e := by decide

theorem twoFail (code : Fin 6 → Fin 4) :
    ¬ (∀ k l, code k = code l → (∀ i j : Fin 3, i = arm k j ↔ i = arm l j)) := by
  intro good
  have inj (k l) (h : code k = code l) := (cross_iff k l).mp (good k l h)
  rcases pigeon (code 0) (code 1) (code 2) (code 3) (code 4) with
    h | h | h | h | h | h | h | h | h | h <;>
      have bad := inj _ _ h <;> contradiction

-- A concrete typed two-result computation. Equality of values alone
-- cannot tell whether the same wrapper occurrence was used twice.
def transportPair {α : Type} (D : α → Type) {b c : α} (h : b = c) (d : D b) :
    D c × PLift (D c = D b) :=
  let w := id (congrArg D h.symm)
  (Eq.mpr w d, ⟨w⟩)

theorem typedPair {α : Type} (D : α → Type) {b c : α} (h : b = c) (d : D b) :
    transportPair D h d = ((h ▸ d : D c), ⟨congrArg D h.symm⟩) := by
  cases h
  rfl

end MultiCut
