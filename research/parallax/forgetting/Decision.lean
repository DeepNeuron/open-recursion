import Std

namespace Forgetting
variable {S V E P L A Y : Type}

/-- The encoder sees the acquired record and the free view. The decoder
    sees the same view and one label, then selects a continuation policy. -/
def Feasible (view : S → V) (obs : S → E) (ok : S → P → Prop) (Label : Type) :=
  ∃ (encode : V → E → Label) (decode : V → Label → P),
    ∀ s, ok s (decode (view s) (encode (view s) (obs s)))

/-- A menu suffices exactly when each evidence cell has a single acceptable
    policy from that menu. A view can reuse another view's entire alphabet. -/
theorem cover (view : S → V) (obs : S → E) (ok : S → P → Prop) :
    Feasible view obs ok L ↔
    ∃ menu : V → L → P, ∀ v e, ∃ l, ∀ s, view s = v → obs s = e → ok s (menu v l) := by
  constructor
  · rintro ⟨enc, dec, works⟩
    refine ⟨dec, fun v e => ⟨enc v e, ?_⟩⟩
    intro s hv he
    subst v e
    exact works s
  · rintro ⟨menu, h⟩
    exact ⟨fun v e => Classical.choose (h v e), menu, fun s =>
      Classical.choose_spec (h (view s) (obs s)) s rfl rfl⟩

theorem lost (view : S → V) (obs : S → E) (ok : S → P → Prop) (s t : S)
    (hv : view s = view t) (he : obs s = obs t) (apart : ∀ p, ok s p → ¬ ok t p) :
    ¬ Feasible view obs ok L := by
  rintro ⟨enc, dec, works⟩
  have x := works s
  rw [hv, he] at x
  exact apart _ x (works t)

/-- All pairs have an acceptable action yet all three together have none. -/
theorem pairTrap :
    (∀ i j : Fin 3, ∃ p : Fin 3, i ≠ p ∧ j ≠ p) ∧
    ¬ (∃ p : Fin 3, ∀ i : Fin 3, i ≠ p) := by
  constructor
  · intro i j
    by_cases h : i ≠ 0 ∧ j ≠ 0
    · exact ⟨0, h⟩
    by_cases h' : i ≠ 1 ∧ j ≠ 1
    · exact ⟨1, h'⟩
    exact ⟨2, by omega⟩
  · rintro ⟨p, h⟩
    exact h p rfl

/-- The causal comparison fixes the external state and policy. -/
def influence (allowed : S → L → L → Prop) (π : S → L → A) (target : S → A → Y) :=
  ∃ s x y, allowed s x y ∧ target s (π s x) ≠ target s (π s y)

theorem mediated (allowed : S → L → L → Prop) (π : S → L → A) (target : S → A → Y)
    (h : influence allowed π target) :
    ∃ s x y, allowed s x y ∧ π s x ≠ π s y := by
  obtain ⟨s,x,y,edge,ne⟩ := h
  exact ⟨s,x,y,edge, fun e => ne (congrArg (target s) e)⟩

/-- Two switches can each be pivotal on every edge even though their
    signed marginal effects cancel and flipping both preserves the target. -/
def parity (a b : Bool) := xor a b

theorem interaction :
    (∀ a b, parity a b ≠ parity (!a) b ∧ parity a b ≠ parity a (!b) ∧
      parity a b = parity (!a) (!b)) ∧
    (∀ a, (parity a false).toNat + (parity a true).toNat = 1) := by decide

/-- Exact imitation *at every visited state*, with shared dynamics,
    forces the same execution. Matching an initial decision alone does not. -/
def path (step : S → A → S) (π : S → A) (s : S) : Nat → S
  | 0 => s
  | n+1 => let t := path step π s n; step t (π t)

theorem exactPath (step : S → A → S) (π ρ : S → A) (s : S)
    (h : ∀ n, π (path step π s n) = ρ (path step π s n)) :
    ∀ n, path step π s n = path step ρ s n := by
  intro n
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [path]
    rw [h n, ih]

/-- For any horizon n before the cue is needed, both policies choose
    identical actions in both hidden worlds. On the last step one ignores
    the cue. True means guard. Loss is first assessed on that last step. -/
def expert (n : Nat) (hot : Bool) (t : Nat) := if t < n then decide (t % 2 = 0) else hot
def blind (n : Nat) (t : Nat) := expert n false t
def loss (burn fee : Nat) (hot guard : Bool) :=
  if hot then (if guard then 0 else burn) else (if guard then fee else 0)

theorem delayed (n burn fee : Nat) :
    (∀ hot t, t < n → expert n hot t = blind n t) ∧
    loss burn fee true (blind n n) = burn ∧ loss burn fee true (expert n true n) = 0 := by
  constructor
  · intro hot t ht
    simp [blind, expert, ht]
  · simp [loss, expert, blind]

/-- Forgetting the cue forces a tradeoff only if both mistakes matter.
    The optimal worst-case cost is the smaller of burn and nuisance. -/
theorem fallback (burn fee : Nat) :
    (∀ g, min burn fee ≤ max (loss burn fee true g) (loss burn fee false g)) ∧
    ∃ g, max (loss burn fee true g) (loss burn fee false g) = min burn fee := by
  constructor
  · intro g
    cases g <;> simp [loss] <;> omega
  · by_cases h : burn ≤ fee
    · exact ⟨false, by simp [loss, Nat.min_eq_left h]⟩
    · exact ⟨true, by simp [loss, Nat.min_eq_right (by omega : fee ≤ burn)]⟩

private theorem once (d : Nat) (xs : List Nat) (nd : xs.Nodup) (h : d ∈ xs) :
    xs.count d = 1 := by
  induction xs with
  | nil => simp at h
  | cons a xs ih =>
    obtain ⟨ha, nt⟩ := List.nodup_cons.mp nd
    rcases List.mem_cons.mp h with eq | rest
    · subst a
      simp [List.count_eq_zero_of_not_mem ha]
    · have ne : a ≠ d := fun eq => ha (eq.symm ▸ rest)
      simp [List.count_cons, ne, ih nt rest]

/-- All n equally weighted possibilities after each fixed history.
    Every deterministic guess hits exactly one, regardless of code size. -/
theorem display {n : Nat} (guess : E → Fin n) (histories : List E) :
    (histories.map fun e => (List.range n).count (guess e).val).sum = histories.length := by
  induction histories with
  | nil => rfl
  | cons e es ih =>
    have one := once (guess e).val (List.range n) List.nodup_range
      (List.mem_range.mpr (guess e).isLt)
    rw [List.map_cons, List.sum_cons, one, ih, List.length_cons, Nat.add_comm]

#print axioms cover
#print axioms lost
#print axioms pairTrap
#print axioms mediated
#print axioms interaction
#print axioms exactPath
#print axioms delayed
#print axioms fallback
#print axioms display
end Forgetting
