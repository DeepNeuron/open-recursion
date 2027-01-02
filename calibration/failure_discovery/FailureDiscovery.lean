import Std

namespace FailureDiscovery

variable {X G Y : Type} (group : X → G) (seen : X → Option Y)

def Extends (f : X → Y) : Prop :=
  ∀ x y, seen x = some y → f x = y

def Invariant (f : X → Y) : Prop :=
  ∀ x y, group x = group y → f x = f y

def Compatible : Prop :=
  ∀ x y, group x = group y → ∀ a b, seen x = some a → seen y = some b → a = b

def Covered : Prop :=
  ∀ x y, group x = group y → x ≠ y → (seen x).isSome = true

-- Complete each class with its observed value, or a default for unseen classes.
theorem completion_iff (defaultValue : Y) :
    (∃ f, Extends seen f ∧ Invariant group f) ↔ Compatible group seen := by
  classical
  constructor
  · rintro ⟨f, ex, inv⟩ x y eq a b ha hb
    exact (ex x a ha).symm.trans ((inv x y eq).trans (ex y b hb))
  · intro h
    let available (g : G) (v : Y) := ∃ x, group x = g ∧ seen x = some v
    let pick (g : G) := if e : ∃ v, available g v then Classical.choose e else defaultValue
    refine ⟨fun x => pick (group x), ?_, fun _ _ he => congrArg pick he⟩
    intro x v hv
    have existsValue : ∃ w, available (group x) w := ⟨v, x, rfl, hv⟩
    change pick (group x) = v
    simp only [pick, dif_pos existsValue]
    obtain ⟨y, eq, hy⟩ := Classical.choose_spec existsValue
    exact h y x eq _ _ hy hv

theorem covered_suffices (h : Compatible group seen) (full : Covered group seen)
    (f : X → Y) (ex : Extends seen f) : Invariant group f := by
  intro x y eq
  by_cases same : x = y
  · exact congrArg f same
  obtain ⟨a, ha⟩ := Option.isSome_iff_exists.mp (full x y eq same)
  obtain ⟨b, hb⟩ := Option.isSome_iff_exists.mp (full y x eq.symm (Ne.symm same))
  exact (ex x a ha).trans ((h x y eq a b ha hb).trans (ex y b hb).symm)

-- Flip one unobserved input. Its peer may itself be unobserved.
theorem hidden_exception (other : Y → Y) (different : ∀ v, other v ≠ v)
    (gap : ¬ Covered group seen) (f : X → Y) (ex : Extends seen f) :
    ∃ g, Extends seen g ∧ ¬ Invariant group g := by
  classical
  simp only [Covered, Classical.not_forall, Classical.not_imp] at gap
  obtain ⟨x, y, eq, ne, missing⟩ := gap
  let g (z : X) := if z = x then other (f y) else f z
  refine ⟨g, ?_, ?_⟩
  · intro z v hz
    by_cases e : z = x
    · subst z
      exact (missing (by simp [hz])).elim
    · simpa [g, e] using ex z v hz
  · intro inv
    have bad := inv x y eq
    exact different (f y) (by simpa [g, Ne.symm ne] using bad)

theorem ambiguous_iff (v : Y) (other : Y → Y) (different : ∀ a, other a ≠ a) :
    ((∃ f, Extends seen f ∧ Invariant group f) ∧
      (∃ g, Extends seen g ∧ ¬ Invariant group g)) ↔
      Compatible group seen ∧ ¬ Covered group seen := by
  rw [completion_iff group seen v]
  constructor
  · rintro ⟨h, g, ex, bad⟩
    exact ⟨h, fun full => bad (covered_suffices group seen h full g ex)⟩
  · rintro ⟨h, gap⟩
    obtain ⟨f, ex, _⟩ := (completion_iff group seen v).mpr h
    exact ⟨h, hidden_exception group seen other different gap f ex⟩

-- Equal output does not establish absolute correctness without a trusted anchor.
theorem anchor_transfer (f expected : X → Y) (hf : Invariant group f)
    (he : Invariant group expected)
    (anchors : ∀ x, ∃ y, group x = group y ∧ f y = expected y) : f = expected := by
  funext x
  obtain ⟨y, eq, hit⟩ := anchors x
  exact (hf x y eq).trans (hit.trans (he x y eq).symm)

theorem constant_miss (a b : Y) (ne : a ≠ b) (x : X) :
    Invariant group (fun _ => a) ∧ (fun _ : X => a) x ≠ b :=
  ⟨fun _ _ _ => rfl, ne⟩

-- Executable finite checker. Compare all pairs independently of Python's
-- per-class first-report algorithm.
variable {n : Nat}
def agrees (a b : Option Bool) : Bool :=
  match a, b with
  | some x, some y => x == y
  | _, _ => true

def ok (c : Fin n → Nat) (s : Fin n → Option Bool) : Bool :=
  (List.finRange n).all fun x => (List.finRange n).all fun y =>
    c x != c y || agrees (s x) (s y)

def full (c : Fin n → Nat) (s : Fin n → Option Bool) : Bool :=
  (List.finRange n).all fun x => (List.finRange n).all fun y =>
    c x != c y || x == y || (s x).isSome

theorem agrees_iff (a b : Option Bool) :
    agrees a b = true ↔ ∀ v w, a = some v → b = some w → v = w := by
  cases a <;> cases b <;> simp [agrees]

private theorem memAll (x : Fin n) : x ∈ List.finRange n := by
  apply List.mem_of_getElem (i := x.val) (h := by simp)
  simp [List.getElem_finRange]

theorem ok_iff (c : Fin n → Nat) (s : Fin n → Option Bool) :
    ok c s = true ↔ Compatible c s := by
  simp [ok, Compatible, agrees_iff, memAll, Classical.or_iff_not_imp_left]

theorem full_iff (c : Fin n → Nat) (s : Fin n → Option Bool) :
    full c s = true ↔ Covered c s := by
  simp [full, Covered, or_assoc, memAll, Classical.or_iff_not_imp_left]

def verdict (c : Fin n → Nat) (s : Fin n → Option Bool) : Char :=
  if ok c s then (if full c s then 'I' else '?') else 'V'

theorem violation_iff (c : Fin n → Nat) (s : Fin n → Option Bool) :
    verdict c s = 'V' ↔ ¬ ∃ f, Extends s f ∧ Invariant c f := by
  rw [completion_iff c s false, ← ok_iff]
  unfold verdict
  cases ok c s <;> cases full c s <;> decide

theorem unresolved_iff (c : Fin n → Nat) (s : Fin n → Option Bool) :
    verdict c s = '?' ↔ ((∃ f, Extends s f ∧ Invariant c f) ∧
      (∃ g, Extends s g ∧ ¬ Invariant c g)) := by
  rw [ambiguous_iff c s false Bool.not (by intro b; cases b <;> decide),
      ← ok_iff, ← full_iff]
  unfold verdict
  cases ok c s <;> cases full c s <;> decide

theorem invariant_iff (c : Fin n → Nat) (s : Fin n → Option Bool) :
    verdict c s = 'I' ↔ ∀ f, Extends s f → Invariant c f := by
  have ex : ∃ f, Extends s f := by
    refine ⟨fun x => (s x).getD false, ?_⟩
    intro x v h
    simp [h]
  have criterion : verdict c s = 'I' ↔ Compatible c s ∧ Covered c s := by
    rw [← ok_iff, ← full_iff]
    unfold verdict
    cases ok c s <;> cases full c s <;> decide
  rw [criterion]
  constructor
  · rintro ⟨h, allSeen⟩
    exact covered_suffices c s h allSeen
  · intro h
    obtain ⟨f, ef⟩ := ex
    refine ⟨(completion_iff c s false).mp ⟨f, ef, h f ef⟩, ?_⟩
    apply Classical.byContradiction
    intro gap
    obtain ⟨g, eg, bad⟩ := hidden_exception c s Bool.not
      (by intro b; cases b <;> decide) gap f ef
    exact bad (h g eg)

-- Enumerate the 15 partitions of four inputs in first-occurrence order.
def four {A : Type} (p q r s : A) : Fin 4 → A
  | 0 => p
  | 1 => q
  | 2 => r
  | 3 => s

def reports : List (Option Bool) := [none, some false, some true]

end FailureDiscovery

open FailureDiscovery

def main : IO Unit := do
  for b in [:2] do
    for c in [:b + 2] do
      for d in [:max b c + 2] do
        let mut line := ""
        for p in reports do
          for q in reports do
            for r in reports do
              for s in reports do
                line := line.push (verdict (four 0 b c d) (four p q r s))
        IO.println s!"0{b}{c}{d} {line}"
