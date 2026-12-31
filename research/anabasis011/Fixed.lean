import Adaptive
namespace Becoming

-- The same report is feasible for two sources iff the number of
-- different predictions can be paid for from their two error budgets.
def gap (a b : Source) : List Load → Nat
  | [] => 0
  | q :: qs => (if reacts a q = reacts b q then 0 else 1) + gap a b qs

def feasible (s : Source) : List Load → List Bool → Nat → Prop
  | [], [], _ => True
  | q :: qs, r :: rs, k =>
    let charge := if reacts s q = r then 0 else 1
    charge ≤ k ∧ feasible s qs rs (k-charge)
  | _, _, _ => False

theorem overlap (a b : Source) (qs : List Load) (u v : Nat) :
    (∃ rs, feasible a qs rs u ∧ feasible b qs rs v) ↔ gap a b qs ≤ u+v := by
  induction qs generalizing u v with
  | nil => exact ⟨fun _ => Nat.zero_le _, fun _ => ⟨[], trivial, trivial⟩⟩
  | cons q qs ih =>
    constructor
    · rintro ⟨rs,ha,hb⟩
      cases rs with
      | nil => simp [feasible] at ha
      | cons r rs =>
        simp only [feasible] at ha hb
        have h := (ih _ _).mp ⟨rs,ha.2,hb.2⟩
        cases ea : reacts a q <;> cases eb : reacts b q <;> cases r <;>
          simp [gap,ea,eb] at ha hb h ⊢ <;> omega
    · intro h
      by_cases eq : reacts a q = reacts b q
      · obtain ⟨rs,ha,hb⟩ := (ih u v).mpr (by simpa [gap,eq] using h)
        exact ⟨reacts b q :: rs, by simp [feasible,eq,ha,hb]⟩
      · simp [gap,eq] at h
        by_cases pos : 0 < u
        · obtain ⟨rs,ha,hb⟩ := (ih (u-1) v).mpr (by omega)
          exact ⟨reacts b q :: rs, by simp [feasible,eq,ha,hb]; exact pos⟩
        · have pv : 0 < v := by omega
          obtain ⟨rs,ha,hb⟩ := (ih u (v-1)).mpr (by omega)
          exact ⟨reacts a q :: rs, by simp [feasible,Ne.symm eq,ha,hb]; exact pv⟩

def separates (qs : List Load) (e : Nat) :=
  ∀ a b : Source, a ≠ b → e+e < gap a b qs

theorem uniqueSource (qs : List Load) (e : Nat) :
    separates qs e ↔ ∀ a b rs, feasible a qs rs e → feasible b qs rs e → a = b := by
  constructor
  · intro h a b rs ha hb
    by_cases eq : a = b
    · exact eq
    · exact False.elim (Nat.not_lt.mpr ((overlap a b qs e e).mp ⟨rs,ha,hb⟩) (h a b eq))
  · intro h a b ne
    apply Nat.lt_of_not_ge
    intro close
    obtain ⟨rs,ha,hb⟩ := (overlap a b qs e e).mpr close
    exact ne (h _ _ _ ha hb)

-- Each load separates exactly one adjacent pair.
theorem accounting (qs : List Load) :
    gap 0 1 qs + gap 1 2 qs + gap 2 3 qs = qs.length := by
  induction qs with
  | nil => rfl
  | cons q qs ih =>
    have single : ∀ z : Load, gap 0 1 [z] + gap 1 2 [z] + gap 2 3 [z] = 1 := by decide
    specialize single q
    simp only [gap, List.length_cons] at single ⊢
    omega

theorem fixedLower (qs : List Load) (e : Nat) (ok : separates qs e) :
    3*(2*e+1) ≤ qs.length := by
  have h := accounting qs
  have h0 := ok 0 1 (by decide)
  have h1 := ok 1 2 (by decide)
  have h2 := ok 2 3 (by decide)
  omega

end Becoming
