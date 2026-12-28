import Std

namespace BlockOrder

/- For one proposed batch, 'none' leaves an event uncontracted.
   'some k' gives it the common time of block k. -/
variable {V K : Type} (E : V → V → Prop) (owner : V → Option K)

/-- Start by actually leaving k. In particular a purely internal edge
    does not give a self-loop. Then follow original edges only. -/
inductive FromBlock (k : K) : V → Prop where
  | exit {u v} : owner u = some k → E u v → owner v ≠ some k → FromBlock k v
  | step {u v} : FromBlock k u → E u v → FromBlock k v

def Before (a b : K) := ∃ v, FromBlock E owner a v ∧ owner v = some b

def Ordered := ∃ s : K → Nat, ∀ a b, Before E owner a b → s a < s b

def Schedule := ∃ (t : V → Nat) (s : K → Nat),
  (∀ x k, owner x = some k → t x = s k) ∧
  ∀ x y, E x y → (owner x = none ∨ owner x ≠ owner y) → t x < t y

theorem necessary (h : Schedule E owner) : Ordered E owner := by
  obtain ⟨t, s, bind, edge⟩ := h
  refine ⟨s, ?_⟩
  rintro a b ⟨v, path, hv⟩
  have less : ∀ x, FromBlock E owner a x → s a < t x := by
    intro x p
    induction p with
    | exit hu e outside =>
      rw [← bind _ _ hu]
      exact edge _ _ e (.inr (fun eq => outside (eq.symm.trans hu)))
    | @step u w _ e ih =>
      by_cases same : owner u = owner w
      · cases hu : owner u with
        | none => exact Nat.lt_trans ih (edge u w e (.inl hu))
        | some k =>
          rw [bind w k (same.symm.trans hu), ← bind u k hu]
          exact ih
      · exact Nat.lt_trans ih (edge u w e (.inr same))
  rw [← bind v b hv]
  exact less _ path

-- Tightest upper bound of a finite set of natural numbers, with zero baseline.
private theorem ceilingExists (P : K → Prop) (s : K → Nat) (ks : List K) :
    ∃ m : Nat, ∀ b : Nat, m ≤ b ↔ ∀ k ∈ ks, P k → s k + 1 ≤ b := by
  classical
  induction ks with
  | nil => exact ⟨0, by simp⟩
  | cons k ks ih =>
    obtain ⟨m, spec⟩ := ih
    by_cases hk : P k
    · exact ⟨max (s k + 1) m, by simp [Nat.max_le, spec, hk]⟩
    · exact ⟨m, by simp [spec, hk]⟩

/-- Embed the ordered blocks in bands of width B. Uncontracted events
    go just after their latest predecessor block in original rank order. -/
theorem sufficient (rank : V → Nat) (B : Nat) (positive : 0 < B)
    (bounded : ∀ x, rank x + 1 < B) (dag : ∀ u v, E u v → rank u < rank v)
    (ks : List K) (covers : ∀ k, k ∈ ks)
    (h : Ordered E owner) : Schedule E owner := by
  classical
  obtain ⟨s, before⟩ := h
  have existsBand (x : V) := ceilingExists (fun k => FromBlock E owner k x) s ks
  let band (x : V) := Classical.choose (existsBand x)
  have spec (x : V) (b : Nat) :
      band x ≤ b ↔ ∀ k ∈ ks, FromBlock E owner k x → s k + 1 ≤ b :=
    Classical.choose_spec (existsBand x) b
  have lower (x : V) (k : K) (p : FromBlock E owner k x) : s k + 1 ≤ band x :=
    (spec x (band x)).mp (Nat.le_refl _) k (covers k) p
  let block (k : K) := (s k + 1) * B
  let t (x : V) := match owner x with
    | some k => block k
    | none => band x * B + (rank x + 1)
  refine ⟨t, block, ?_, ?_⟩
  · intro x k hx
    simp [t, hx]
  intro u v e strict
  have lt := dag u v e
  have ub := bounded u
  cases hu : owner u with
  | none =>
    cases hv : owner v with
    | none =>
      have mono := (spec u (band v)).mpr (fun k _ p => lower v k (.step p e))
      have := Nat.mul_le_mul_right B mono
      simp only [t, hu, hv]
      exact Nat.add_lt_add_of_le_of_lt this (Nat.succ_lt_succ lt)
    | some b =>
      have le := (spec u (s b)).mpr (fun a _ p => before a b ⟨v, .step p e, hv⟩)
      have := Nat.mul_le_mul_right B le
      simp only [t, hu, hv, block, Nat.add_mul, Nat.one_mul]
      exact Nat.add_lt_add_of_le_of_lt this ub
  | some a =>
    have leave : owner v ≠ some a := by
      rintro same
      simp [hu, same] at strict
    have p : FromBlock E owner a v := .exit hu e leave
    cases hv : owner v with
    | none =>
      have := Nat.mul_le_mul_right B (lower v a p)
      simp only [t, hu, hv, block]
      exact Nat.lt_of_le_of_lt this (Nat.lt_add_of_pos_right (Nat.succ_pos _))
    | some b =>
      have le := before a b ⟨v, p, hv⟩
      have mul := Nat.mul_le_mul_right B (show s a + 1 ≤ s b from le)
      simp only [t, hu, hv, block]
      rw [Nat.add_mul (s b) 1 B, Nat.one_mul]
      exact Nat.lt_of_le_of_lt mul (Nat.lt_add_of_pos_right positive)

theorem schedule_iff (rank : V → Nat) (B : Nat) (positive : 0 < B)
    (bounded : ∀ x, rank x + 1 < B) (dag : ∀ u v, E u v → rank u < rank v)
    (ks : List K) (covers : ∀ k, k ∈ ks) :
    Schedule E owner ↔ Ordered E owner :=
  ⟨necessary E owner, sufficient E owner rank B positive bounded dag ks covers⟩

end BlockOrder
