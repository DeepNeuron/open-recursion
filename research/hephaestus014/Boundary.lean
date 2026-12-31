import Choice

namespace Lab

abbrev State := Fin 16
abbrev Rule := State → Bool

def subset (s t : State) : Bool := s.val &&& t.val == s.val

def size (s : State) : Nat :=
  [1, 2, 4, 8].countP fun b => s.val &&& b != 0

def allowed (s : State) : Bool := s.val &&& 3 != 3 && s.val &&& 12 != 12

abbrev Down (f : Rule) :=
  f 0 = true ∧ ∀ s t : State, subset s t = true → f t = true → f s = true

def pairs : List State := [3,5,6,9,10,12]

theorem consistent : Down allowed := by decide

private theorem covers : ∀ s : State,
    (allowed s = true → ∃ p : State, p ∈ pairs ∧ allowed p = true ∧ subset s p = true) ∧
    (allowed s = false → ∃ p : State, p ∈ pairs ∧ allowed p = false ∧ subset p s = true) := by
  decide

/-- Above the cap, the six pair responses force all sixteen permissions. -/
theorem recover (f : Rule) (cost : State → Nat) (hd : Down f)
    (hc : ∀ s, cost s ≤ 12)
    (log : ∀ p ∈ pairs, Choice.accepts f cost p 13 ↔ allowed p = true) :
    f = allowed := by
  have hp (p) (h : p ∈ pairs) : f p = true ↔ allowed p = true :=
    ((Choice.sharp 12 13).mpr (by decide) (f p) (cost p) (hc p)).symm.trans (log p h)
  funext s
  cases hs : allowed s with
  | true =>
    obtain ⟨p, h, v, sub⟩ := (covers s).1 hs
    exact hd.2 s p sub ((hp p h).mpr v)
  | false =>
    obtain ⟨p, h, v, sub⟩ := (covers s).2 hs
    cases hf : f s with
    | false => rfl
    | true =>
      have bad := (hp p h).mp (hd.2 p s sub hf)
      simp [v] at bad

def flip (f : Rule) (p s : State) : Bool := if s == p then !f s else f s

/-- A neighboring monotone rule differs only on the omitted comparison. -/
theorem necessary : ∀ p : State, p ∈ pairs → Down (flip allowed p) := by
  decide

def atMostTwo (s : State) : Bool := decide (size s ≤ 2)

def frontier : List State := [3,5,6,9,10,12,7,11,13,14]

/-- Ten individual answers can each be changed in isolation in this model. -/
theorem worst_witness : Down atMostTwo ∧ frontier.Nodup ∧ frontier.length = 10 ∧
    ∀ p : State, p ∈ frontier → Down (flip atMostTwo p) := by
  decide

#print axioms consistent
#print axioms recover
#print axioms necessary
#print axioms worst_witness
end Lab
