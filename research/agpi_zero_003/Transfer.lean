import Agency
import Feedback

open Canary Agency Feedback
namespace Transfer

-- Convert an accepted low-to-high word to writes, using only the canary
-- operands, the previous history and the accepted bit.
def writes : List Bool → Nat → Nat → Nat → List (Nat × Nat)
  | [], _, _, _ => []
  | z :: zs, h, a, b =>
    (key h a b, z.toNat) :: writes zs (nextH a b z.toNat) (a/2) (b/2)

def wanted := (List.range 32).map (Nat.testBit (a₀+b₀))
def entries := writes wanted 0 a₀ b₀

set_option maxRecDepth 8192
set_option maxHeartbeats 4000000

theorem sound : entries.all (fun x => x.2 == gold x.1) = true := by decide +kernel
theorem covers32 : ∀ i : Fin 32, (i.val, gold i.val) ∈ entries := by decide +kernel

-- Fold the writes in order. Writes outside the accepted prefix cannot
-- affect the returned table.
def applyWrites : List (Nat × Nat) → Table → Table
  | [], t => t
  | x :: xs, t => applyWrites xs (fun k => if k = x.1 then x.2 else t k)

theorem keeps (rows : List (Nat × Nat)) (sub : rows ⊆ entries)
    (t : Table) (k : Nat) :
    t k = gold k ∨ (k, gold k) ∈ rows → applyWrites rows t k = gold k := by
  induction rows generalizing t with
  | nil => simp [applyWrites]
  | cons x xs ih =>
    have eq : x.2 = gold x.1 :=
      eq_of_beq (List.all_eq_true.mp sound x (sub (by simp)))
    intro initial
    rw [applyWrites]
    apply ih (by intro y hy; exact sub (by simp [hy]))
    by_cases e : k = x.1
    · left
      simp [e, eq]
    · have ne : (k, gold k) ≠ x := fun he => e (congrArg Prod.fst he)
      simpa [e, ne] using initial

theorem final_and_intermediate (bs : List Batch) (flags : List Bool)
    (size : flags.length = (bs.flatMap Batch.cells).length)
    (limit : faults bs + inversions flags ≤ 1) (law : truth bs = wanted)
    (t : Table) (binary : Binary t) :
    let rows := writes (deliver bs flags) 0 a₀ b₀
    (∀ m, Keeps t (applyWrites (rows.take m) t)) ∧
    (∀ m n a b, a < 2^n → b < 2^n → run t (n+1) 0 a b = a+b →
      run (applyWrites (rows.take m) t) (n+1) 0 a b = a+b) ∧
    (∀ n a b, a < 2^n → b < 2^n → run (applyWrites rows t) (n+1) 0 a b = a+b) := by
  rw [complete bs flags size limit, law]
  have safe (m : Nat) : Keeps t (applyWrites (entries.take m) t) :=
    fun k h => keeps _ (List.take_subset m entries) t k (Or.inl h)
  refine ⟨safe, ?_, ?_⟩
  · intro m n a b ha hb prior
    have eq : run gold (n+1) 0 a b = a+b :=
      Canary.sum gold (fun _ => rfl) n a b 0 ha hb (by decide)
    exact (preserves _ _ binary (safe m) (n+1) 0 a b (prior.trans eq.symm)).trans eq
  · intro n a b ha hb
    have hit : ∀ i : Fin 32, applyWrites entries t i.val = gold i.val :=
      fun i => keeps entries (by intro _ h; exact h) t i.val (Or.inr (covers32 i))
    exact Canary.sum _ hit n a b 0 ha hb (by decide)

#print axioms final_and_intermediate
end Transfer
