import Init

/- Supplement to PRE-9420. Arithmetic of a detector window on a common
   exact integer scale. No assumption of access to the true survival mass. -/
namespace Sufficient.Window

/-- M is total mass, q a bounded-window hit mass and s full survival.
    lo is certified hit mass and gone is independently certified escape.
    Both certificates must refer to the same population and time. -/
structure Evidence (M q s lo gone : Nat) : Prop where
  inside : lo ≤ q
  survives : q ≤ s
  escape : s + gone ≤ M

/-- An upper bound on what the window misses among survivors. -/
theorem miss_bound {M q s lo gone : Nat} (h : Evidence M q s lo gone) :
    s - q ≤ M - (lo + gone) := by
  obtain ⟨_, _, _⟩ := h
  omega

/-- Exact criterion if these two lower bounds exhaust our information.
    Even an exact window reading can leave all its misses unexplained. -/
theorem sharp (M lo gone e : Nat) (consistent : lo + gone ≤ M) :
    (∀ q s, Evidence M q s lo gone → s - q ≤ e) ↔ M ≤ lo + gone + e := by
  constructor
  · intro h
    have := h lo (M-gone) ⟨by omega, by omega, by omega⟩
    omega
  · intro gap q s h
    have := miss_bound h
    omega

/-- A half-tolerance bound on the tail plus a half-tolerance bound on
    the numerical reading suffices. Either alone leaves a gap. -/
theorem error_budget (s q reading half : Nat)
    (tail : q ≤ s ∧ s ≤ q + half)
    (approximation : q ≤ reading + half ∧ reading ≤ q + half) :
    s ≤ reading + 2*half ∧ reading ≤ s + 2*half := by
  omega

/-- The reverse search can terminate if the two reports eventually
    cover all but e units between them. A fuel limit is allowed to fail. -/
def findWindow (M e : Nat) (hit gone : Nat → Nat) : Nat → Option Nat
  | 0 => if M ≤ hit 0 + gone 0 + e then some 0 else none
  | n+1 => if M ≤ hit (n+1) + gone (n+1) + e then some (n+1)
           else findWindow M e hit gone n

theorem search_spec (M e : Nat) (hit gone : Nat → Nat) (n : Nat) :
    match findWindow M e hit gone n with
    | some r => r ≤ n ∧ M ≤ hit r + gone r + e
    | none => ∀ r ≤ n, hit r + gone r + e < M := by
  induction n with
  | zero =>
    by_cases h : M ≤ hit 0 + gone 0 + e <;> simp [findWindow, h] <;> omega
  | succ n ih =>
    by_cases hn : M ≤ hit (n+1) + gone (n+1) + e
    · simp [findWindow, hn]
    · rw [findWindow, if_neg hn]
      cases h : findWindow M e hit gone n with
      | none =>
        rw [h] at ih
        simp only at ih ⊢
        intro r hr
        by_cases hlast : r = n+1
        · subst r
          omega
        · exact ih r (by omega)
      | some r =>
        rw [h] at ih
        simp only at ih ⊢
        exact ⟨by omega, ih.2⟩

#guard findWindow 100 5 (fun r => r * 10) (fun _ => 35) 5 == none
#guard findWindow 100 5 (fun r => r * 10) (fun _ => 35) 6 == some 6

#print axioms miss_bound
#print axioms sharp
#print axioms error_budget
#print axioms search_spec

end Sufficient.Window
