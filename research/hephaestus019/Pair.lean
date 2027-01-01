import Weighted

namespace MoralAttention.Weighted

/-- Two distinguished subjects x,y must receive the same transcript.
At each query name their common branch first. Its complement has
no restriction. This condition ends at a joint purchase. -/
inductive Together (x y : Nat) : Nat → List Nat → Prop
  | buy {b xs} (h : price (x::y::xs) ≤ b) : Together x y b xs
  | ask {b xs l r} (split : xs.Perm (l ++ r))
      (same : Together x y b l) (other : Cover b r) : Together x y (b+1) xs

def merged (x y : Nat) := x+y+1

theorem compress {x y b xs} (h : Together x y b xs) :
    Cover b (merged x y :: xs) := by
  induction h with
  | buy h =>
    apply Cover.buy
    simp only [price, merged] at *
    omega
  | ask split _ other ih => exact .ask (.cons _ split) ih other

private theorem mark {z : Nat} {xs l r : List Nat} (h : (z::xs).Perm (l++r)) :
    (∃ t, xs.Perm (t++r) ∧ l.Perm (z::t)) ∨
    (∃ t, xs.Perm (t++l) ∧ r.Perm (z::t)) := by
  have mem : z ∈ l ++ r := h.mem_iff.mp (by simp)
  rcases List.mem_append.mp mem with a | a
  · have p := List.perm_cons_erase a
    exact .inl ⟨_,(h.trans (p.append (.refl r))).cons_inv,p⟩
  · have p := List.perm_cons_erase a
    have g := h.trans List.perm_append_comm
    exact .inr ⟨_,(g.trans (p.append (.refl l))).cons_inv,p⟩

theorem expand (x y b : Nat) (xs : List Nat)
    (h : Cover b (merged x y :: xs)) : Together x y b xs := by
  induction b generalizing xs with
  | zero =>
    have a := necessary h
    rw [mass, Nat.pow_zero] at a
    have := positive (merged x y)
    omega
  | succ b ih =>
    cases h with
    | buy cost =>
      apply Together.buy
      simp only [price, merged] at *
      omega
    | ask split left right =>
      rcases mark split with ⟨t,p,u⟩ | ⟨t,p,u⟩
      · apply Together.ask p _ right
        apply ih
        apply sufficient
        rw [← perm_mass u]
        exact necessary left
      · apply Together.ask p _ left
        apply ih
        apply sufficient
        rw [← perm_mass u]
        exact necessary right

/-- An exact test for whether every covering plan must distinguish
two given urgent identities, even after multiple adaptive queries. -/
theorem pair_test (x y b : Nat) (xs : List Nat) :
    Together x y b xs ↔ units (merged x y) + mass xs ≤ 2^b := by
  rw [← mass, ← capacity]
  exact ⟨compress,expand x y b xs⟩

theorem three_subjects :
    ¬ Together 1 0 3 [0] ∧ Together 0 0 3 [1] := by
  simp only [pair_test]
  decide

#print axioms compress
#print axioms expand
#print axioms pair_test
#print axioms three_subjects
end MoralAttention.Weighted
