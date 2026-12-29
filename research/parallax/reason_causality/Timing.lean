import Std

namespace Cause

structure Window where
  lo : Nat
  hi : Nat
  valid : lo ≤ hi

def Inside (w : Window) (t : Nat) := w.lo ≤ t ∧ t ≤ w.hi

/-- Unknown endpoints may vary independently, including equal ticks. -/
theorem precedence (r k : Window) :
    (∀ a b, Inside r a → Inside k b → a < b) ↔ r.hi < k.lo := by
  constructor
  · exact fun h => h _ _ ⟨r.valid,Nat.le_refl _⟩ ⟨Nat.le_refl _,k.valid⟩
  · rintro h a b ⟨_,ah⟩ ⟨bl,_⟩
    omega

theorem nonprecedence (r k : Window) :
    (∀ a b, Inside r a → Inside k b → b ≤ a) ↔ k.hi ≤ r.lo := by
  constructor
  · exact fun h => h _ _ ⟨Nat.le_refl _,r.valid⟩ ⟨k.valid,Nat.le_refl _⟩
  · rintro h a b ⟨al,_⟩ ⟨_,bh⟩
    omega

theorem ambiguous (r k : Window) (possible : r.lo < k.hi) (overlap : k.lo ≤ r.hi) :
    (∃ a b, Inside r a ∧ Inside k b ∧ a < b) ∧
    (∃ a b, Inside r a ∧ Inside k b ∧ b ≤ a) :=
  ⟨⟨_,_,⟨Nat.le_refl _,r.valid⟩,⟨k.valid,Nat.le_refl _⟩,possible⟩,
   ⟨_,_,⟨r.valid,Nat.le_refl _⟩,⟨Nat.le_refl _,k.valid⟩,overlap⟩⟩

/-- Fix all state through the tick before an isolated reason challenge.
    Lock means the output is invariant to every later input in the model. -/
def LockedBefore (available lock : Nat) (response : Bool → Bool) :=
  lock ≤ available → ∀ r s, response r = response s

theorem influence_requires_time (available lock : Nat) (response : Bool → Bool)
    (locked : LockedBefore available lock response)
    (diff : response false ≠ response true) : available < lock :=
  Nat.lt_of_not_ge fun late => diff (locked late false true)

theorem earlier_is_insufficient (a k : Nat) (early : a < k) :
    ∃ f g, LockedBefore a k f ∧ LockedBefore a k g ∧
      f true = g true ∧ f false ≠ g false :=
  ⟨id,fun _ => true,fun h => (Nat.not_le.mpr early h).elim,
   fun h => (Nat.not_le.mpr early h).elim,rfl,by decide⟩

/-- A report logged at 2 before announcement at 4 fits both a decision
    locked at 1 and one locked at 3. The lock is absent from the record. -/
theorem hidden_lock :
    ∃ report announcement k₁ k₂ : Nat,
      k₁ < report ∧ report < k₂ ∧ k₂ < announcement :=
  ⟨2,4,1,3,by decide⟩

end Cause
