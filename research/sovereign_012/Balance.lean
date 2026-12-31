import Std
namespace Balance

/-- At a tick where the original detector fires, every lit tick of the
signal contributes once as the new delay ranges over a full turn. -/
def total (weight : Nat) (hits : List Bool) : Nat :=
  (hits.map (fun b => if b then weight else 0)).sum

theorem conservation (w : Nat) (hits : List Bool) :
    total w hits = hits.count true * w := by
  induction hits with
  | nil => simp [total]
  | cons b bs ih =>
    cases b <;> simp [total, Nat.add_mul] at * <;> omega

-- Each column is the readout with one particular extra delay.
def bank (delays : List Nat) (countAt : Nat → Nat) :=
  (delays.map countAt).sum

theorem sumSwap (ds ts : List Nat) (f : Nat → Nat → Nat) :
    bank ds (fun d => bank ts (fun t => f d t)) =
      bank ts (fun t => bank ds (fun d => f d t)) := by
  induction ds with
  | nil =>
    induction ts with
    | nil => rfl
    | cons x xs ih => simpa [bank] using ih
  | cons d ds ih =>
    change bank ts (fun t => f d t) + bank ds (fun e => bank ts (fun t => f e t)) = _
    rw [ih]
    clear ih
    induction ts with
    | nil => rfl
    | cons t ts ih =>
      simp [bank] at *
      omega

-- A supplied full-period condition: each row sums to w before masking.
theorem allDelays (ds ts : List Nat) (hit : Nat → Bool)
    (signal : Nat → Nat → Nat) (w : Nat) (full : ∀ t, bank ds (fun d => signal d t) = w) :
    bank ds (fun d => bank ts (fun t => if hit t then signal d t else 0)) =
      (ts.map hit).count true * w := by
  rw [sumSwap ds ts (fun d t => if hit t then signal d t else 0)]
  rw [← conservation]
  unfold bank total
  simp only [List.map_map]
  congr 2
  funext t
  cases h : hit t with
  | true => simpa [h] using (show (ds.map (fun d => signal d t)).sum = w from full t)
  | false =>
    simp [h]
    clear full
    induction ds with
    | nil => rfl
    | cons d ds ih =>
      simp at *
      exact ih

theorem strict (ds : List Nat) (a b : Nat → Nat)
    (le : ∀ i ∈ ds, a i ≤ b i) (x : Nat) (hx : x ∈ ds) (lt : a x < b x) :
    bank ds a < bank ds b := by
  have weak (l : List Nat) (h : ∀ i ∈ l, a i ≤ b i) : bank l a ≤ bank l b := by
    induction l with
    | nil => exact Nat.le_refl _
    | cons y ys ih =>
      have h1 := h y (by simp)
      have h2 := ih (fun i hi => h i (by simp [hi]))
      simp [bank] at *
      omega
  induction ds with
  | nil => simp at hx
  | cons y ys ih =>
    have tail := fun i (hi : i ∈ ys) => le i (by simp [hi])
    have head := le y (by simp)
    rcases List.mem_cons.mp hx with eq|mem
    · have h := weak ys tail
      subst y
      simp [bank] at *
      omega
    · have h := ih tail mem
      simp [bank] at *
      omega

theorem opposite (ds : List Nat) (a b : Nat → Nat)
    (equal : bank ds a = bank ds b) (x : Nat) (hx : x ∈ ds) (lt : a x < b x) :
    ∃ y ∈ ds, b y < a y := by
  by_cases h : ∃ y ∈ ds, b y < a y
  · exact h
  · have le : ∀ i ∈ ds, a i ≤ b i :=
      fun i hi => Nat.le_of_not_gt (fun hi' => h ⟨i,hi,hi'⟩)
    exact False.elim ((Nat.ne_of_lt (strict ds a b le x hx lt)) equal)
#print axioms opposite
#print axioms allDelays
end Balance

namespace Balance
def added (ticks : List Nat) (hit : Nat → Bool) (s : Nat → Nat → Nat) (d : Nat) :=
  bank ticks (fun t => if hit t then s d t else 0)

theorem companion (ds ts : List Nat) (ha hb : Nat → Bool)
    (a b : Nat → Nat → Nat) (weight : Nat)
    (fa : ∀ t, bank ds (fun d => a d t) = weight)
    (fb : ∀ t, bank ds (fun d => b d t) = weight)
    (tie : (ts.map ha).count true = (ts.map hb).count true)
    (x : Nat) (hx : x ∈ ds)
    (gap : added ts ha a x < added ts hb b x) :
    ∃ y ∈ ds, y ≠ x ∧ added ts hb b y < added ts ha a y := by
  have eq : bank ds (added ts ha a) = bank ds (added ts hb b) := by
    unfold added
    rw [allDelays ds ts ha a weight fa, allDelays ds ts hb b weight fb, tie]
  obtain ⟨y, hy, h⟩ := opposite ds _ _ eq x hx gap
  exact ⟨y, hy, fun p => by subst y; exact (Nat.lt_asymm gap h), h⟩
#print axioms companion
end Balance
