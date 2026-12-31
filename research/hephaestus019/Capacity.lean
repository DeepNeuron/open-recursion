import Std

namespace MoralAttention

/-- Reach b n k s describes a tree on n possible urgent identities with
b credits. It covers the urgent subject in k worlds and leaves the
known dependent unprotected in s worlds. A query partitions the worlds.
All subset queries are available. Empty branches are permitted. -/
inductive Reach : Nat → Nat → Nat → Nat → Prop
  | keep {b n k} (size : k ≤ n) (cost : k + 1 ≤ b) : Reach b n k 0
  | skipD {b n k} (size : k ≤ n) (cost : k ≤ b) : Reach b n k n
  | ask {b l r i j u v} (left : Reach b l i u) (right : Reach b r j v) :
      Reach (b+1) (l+r) (i+j) (u+v)

/-- Most urgent identities that one can always cover. -/
def cap : Nat → Nat
  | 0 => 0
  | b+1 => 2^b

theorem doubles (b : Nat) : cap (b+1) = 2 * cap b ∨ b = 0 := by
  cases b with
  | zero => exact Or.inr rfl
  | succ b => exact Or.inl (by simp [cap, Nat.pow_succ, Nat.mul_comm])

theorem linear (b : Nat) : b ≤ cap b := by
  induction b with
  | zero => exact Nat.zero_le _
  | succ b ih =>
    rcases doubles b with h | h
    · cases b with
      | zero => decide
      | succ => omega
    · subst b; decide

private theorem step (b : Nat) : 2 * cap b ≤ cap (b+1) := by
  rcases doubles b with h | h
  · omega
  · subst b; decide

theorem limits {b n k s : Nat} (p : Reach b n k s) :
    k ≤ n ∧ s ≤ n ∧ k ≤ cap b ∧ (s = 0 → k ≤ cap (b-1)) := by
  induction p with
  | @keep b n k size cost => have := linear b; have := linear (b-1); omega
  | @skipD b n k size cost => have := linear b; omega
  | @ask b l r i j u v left right ih jh =>
    have := step b
    have aux : 2 * cap (b-1) ≤ cap b := by
      cases b with
      | zero => decide
      | succ a => exact step a
    simp only [Nat.add_sub_cancel]
    omega

/-- Split into two cells fitting the smaller budget. -/
theorem attain (b n : Nat) (h : n ≤ cap b) : Reach b n n n := by
  induction b generalizing n with
  | zero => exact .skipD (by omega) (by simpa [cap] using h)
  | succ b ih =>
    rcases doubles b with d | d
    · let l := min n (cap b)
      have e : l + (n-l) = n := by unfold l; omega
      have t := Reach.ask (ih l (by unfold l; omega)) (ih (n-l) (by unfold l; omega))
      rwa [e] at t
    · subst b; exact .skipD (by omega) (by simpa [cap] using h)

theorem reserve {b n k s : Nat} (p : Reach b n k s) : Reach (b+1) n k 0 := by
  induction p with
  | keep size cost => exact .keep size (by omega)
  | skipD size cost => exact .keep size (by omega)
  | ask _ _ a b => exact .ask a b

/-- Necessary individual bounds on loss for positive budgets.
A missed urgent case costs H. Skipping the dependent costs D.
If the ceiling is below H every urgent case must be covered. If it
allows H, protecting just the dependent already suffices. -/
def Individual (b n H D t : Nat) : Prop :=
  ∃ k s, Reach b n k s ∧ (k < n → H ≤ t) ∧ (0 < s → D ≤ t)

theorem individual_frontier (b n H D t : Nat) :
    Individual (b+1) n H D t ↔ H ≤ t ∨ n ≤ cap b ∨ (D ≤ t ∧ n ≤ cap (b+1)) := by
  constructor
  · rintro ⟨k,s,p,h,d⟩
    have hlim := limits p
    simp only [Nat.add_sub_cancel] at hlim
    omega
  · rintro (h | h | ⟨d,h⟩)
    · exact ⟨0,0,.keep (by omega) (by omega),fun _ => h,by omega⟩
    · exact ⟨n,0,reserve (attain b n h),by omega,by omega⟩
    · exact ⟨n,n,attain _ _ h,by omega,fun _ => d⟩

/-- Sum of individual maxima may overestimate the loss of a particular
tree, but the lower and upper feasibility tests coincide. -/
def Joint (b n H D t : Nat) : Prop :=
  ∃ k s, Reach b n k s ∧
    (if k < n then H else 0) + (if 0 < s then D else 0) ≤ t

theorem frontier (b n H D t : Nat) :
    Joint (b+1) n H D t ↔ H ≤ t ∨ n ≤ cap b ∨ (D ≤ t ∧ n ≤ cap (b+1)) := by
  constructor
  · rintro ⟨k,s,p,h⟩
    apply (individual_frontier ..).mp
    refine ⟨k,s,p,?_,?_⟩ <;> split at h <;> split at h <;> omega
  · rintro (h | h | ⟨d,h⟩)
    · refine ⟨0,0,.keep (by omega) (by omega),?_⟩
      split <;> simp [h]
    · exact ⟨n,0,reserve (attain b n h),by simp⟩
    · refine ⟨n,n,attain _ _ h,?_⟩
      simp only [Nat.lt_irrefl, if_false, Nat.zero_add]
      split <;> omega

#print axioms limits
#print axioms attain
#print axioms reserve
#print axioms individual_frontier
#print axioms frontier
end MoralAttention
