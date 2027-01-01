import Clocks

namespace HiddenTime

variable {S : Type}

/-- Includes static rules. Each site's schedule can even have its own period. -/
def Short (f : Nat → S) : Prop :=
  (∀ n, f (n+2) = f n) ∨ (∀ n, f (n+3) = f n)

private theorem fifth {f g : Nat → S} (hf : Short f) (hg : Short g)
    (n : Nat) (a : f n = g n) (b : f (n+1) = g (n+1))
    (c : f (n+2) = g (n+2)) (d : f (n+3) = g (n+3)) :
    f (n+4) = g (n+4) := by
  rcases hf with u|u <;> rcases hg with v|v
  · exact (u (n+2)).trans (c.trans (v (n+2)).symm)
  · have same : f n = f (n+1) :=
      a.trans ((v n).symm.trans (d.symm.trans (u (n+1))))
    exact (u (n+2)).trans ((u n).trans (same.trans (b.trans (v (n+1)).symm)))
  · have same : g n = g (n+1) :=
      a.symm.trans ((u n).symm.trans (d.trans (v (n+1))))
    exact (u (n+1)).trans (b.trans (same.symm.trans ((v n).symm.trans (v (n+2)).symm)))
  · exact (u (n+1)).trans (b.trans (v (n+1)).symm)

/-- The first four synchronous readings determine the entire schedule. -/
theorem fourSuffice {f g : Nat → S} (hf : Short f) (hg : Short g)
    (same : ∀ i, i < 4 → f i = g i) : f = g := by
  have window (n : Nat) : f n = g n ∧ f (n+1) = g (n+1) ∧
      f (n+2) = g (n+2) ∧ f (n+3) = g (n+3) := by
    induction n with
    | zero => exact ⟨same 0 (by decide), same 1 (by decide),
                     same 2 (by decide), same 3 (by decide)⟩
    | succ n ih =>
      obtain ⟨a,b,c,d⟩ := ih
      exact ⟨b,c,d,fifth hf hg n a b c d⟩
  funext n
  exact (window n).1

theorem threeInsufficient :
    ∃ f g : Nat → Bool, Short f ∧ Short g ∧
      (∀ i, i < 3 → f i = g i) ∧ f 3 ≠ g 3 := by
  refine ⟨fun n => decide (n % 2 = 1), fun n => decide (n % 3 = 1),
    Or.inl ?_, Or.inr ?_, ?_, by decide⟩
  · intro n
    simp only [decide_eq_decide]
    omega
  · intro n
    simp only [decide_eq_decide]
    omega
  · intro i hi
    simp only [decide_eq_decide]
    omega

/-- If any contrast exists, the reader selects one. Otherwise the first
    four values are constant at every site, so the clock is irrelevant. -/
theorem recover {c d : Clock} {f g : S → Nat → S}
    (hf : ∀ x, Short (f x)) (hg : ∀ x, Short (g x))
    (sync : ∀ x i, i < 4 → readAt c f x i i = readAt d g x i i)
    (extra : (∀ x i, i < 4 → f x i = f x 0) ∨
      ∃ x a b, a < b ∧ b < 4 ∧ f x a ≠ f x b ∧
        readAt c f x a b = readAt d g x a b) :
    readAt c f = readAt d g := by
  have tables : f = g := by
    funext x
    apply fourSuffice (hf x) (hg x)
    intro i hi
    simpa only [aligned] using sync x i hi
  rcases extra with flat | ⟨x,a,b,ab,hb,diff,late⟩
  · subst g
    funext x a t
    have h : f x = fun _ => f x 0 :=
      fourSuffice (hf x) (Or.inl (fun _ => rfl)) (flat x)
    have eq : f x a = f x t := (congrFun h a).trans (congrFun h t).symm
    cases c <;> cases d <;> simp only [readAt, eq]
  · have same := separated diff (sync x a (by omega)) (sync x b hb) late
    rw [same, tables]

def follow (step : S → Nat → Nat → S) (x : S) (a t : Nat) : Nat → List S
  | 0 => []
  | n+1 => let y := step x a t
           y :: follow step y (a+1) (t+1) n

/-- In both worlds the aligned rule alternates by phase. Starting at
    external tick 11 breaks the symmetry, yet the monitored word is fixed. -/
def rhythm (_ : Bool) (n : Nat) := decide (n % 2 = 1)

theorem reversal :
    follow (readAt .age rhythm) false 0 11 4 = [false,true,false,true] ∧
    follow (readAt .external rhythm) false 0 11 4 = [true,false,true,false] ∧
    ¬ ∃ f : Bool → Bool, follow (fun x _ _ => f x) false 0 11 4 =
      [false,true,false,true] := by
  refine ⟨rfl, rfl, ?_⟩
  rintro ⟨f, same⟩
  simp only [follow, List.cons.injEq] at same
  have h := same.2.1
  rw [same.1, same.1] at h
  contradiction

/-- Without a bound on the period, any finite rectangle of old clock
    settings can hide a new response just outside that rectangle. -/
theorem unbounded (n : Nat) :
    ∃ f g : Nat → Bool,
      (∀ k, f (k + (n+2)) = f k) ∧ (∀ k, g (k + (n+2)) = g k) ∧
      (∀ k, k ≤ n → f k = g k) ∧ f (n+1) ≠ g (n+1) := by
  refine ⟨fun _ => false, fun k => decide (k % (n+2) = n+1), fun _ => rfl, ?_, ?_, ?_⟩
  · intro k
    simp only [Nat.add_mod_right]
  · intro k hk
    simp only [Nat.mod_eq_of_lt (show k < n+2 by omega)]
    simp [show k ≠ n+1 by omega]
  · simp only [Nat.mod_eq_of_lt (show n+1 < n+2 by omega)]
    simp

end HiddenTime

#print axioms HiddenTime.fourSuffice
#print axioms HiddenTime.threeInsufficient
#print axioms HiddenTime.recover
#print axioms HiddenTime.reversal
#print axioms HiddenTime.unbounded
