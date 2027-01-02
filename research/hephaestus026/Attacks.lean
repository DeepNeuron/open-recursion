import Missing

namespace Reflexive

-- First component. The second component is 136 minus the first,
-- while the last two are fixed at 62 and 58.
def quiet := [false,false,false,false,false]
def stable : Response := fun _ => 70

def correction : Response
  | false :: false :: _ => 66
  | _ => 70

def cubic : Response
  | false :: false :: false :: _ => 66
  | _ => 70

-- Among the seven nonempty schedules that start with two false bits,
-- use the correction value on exactly the four ending in true.
def splitRecord (s : List Bool) : Int :=
  if s.getD 4 false then correction s else stable s

theorem stableOrder : Limited 5 2 stable := by
  simp [Limited]
  repeat' first | apply And.intro | rfl

theorem pairOrder : Limited 5 2 correction := by
  simp [Limited]
  repeat' first | apply And.intro | rfl

theorem fourthFault :
    seen 5 stable splitRecord = 4 ∧ seen 5 correction splitRecord = 3 ∧
    stable quiet ≠ correction quiet := by decide

theorem cubicOrder : Limited 5 3 cubic := by
  simp [Limited]
  repeat' first | apply And.intro | rfl

theorem silentViolation :
    seen 5 stable cubic = 3 ∧ stable quiet ≠ cubic quiet := by decide

-- Any prior self-review permanently changes the fingerprint.
def persistent (s : List Bool) : Int := if s.contains true then 66 else 70
def natural : Response := fun _ => 66

theorem allExposures (s : List Bool) (h : true ∈ s) : persistent s = natural s := by
  simp [persistent, natural, h]

theorem incompatible : persistent quiet ≠ natural quiet := by decide

theorem noReader :
    ¬ ∃ read : ({s : List Bool // true ∈ s} → Int) → Int,
      ∀ f : Response, read (fun s => f s.val) = f quiet := by
  rintro ⟨read, ok⟩
  have same : (fun s : {s : List Bool // true ∈ s} => persistent s.val) =
      (fun s => natural s.val) := by
    funext s
    exact allExposures s.val s.property
  exact incompatible ((ok persistent).symm.trans ((congrArg read same).trans (ok natural)))

-- A strict order can hide different counts even for purely additive effects.
theorem ranks (k : Int) (lo : 1 ≤ k) (hi : k ≤ 5) :
    80 + 4*k > 84 - 4*k ∧ 84 - 4*k > 55 ∧ 55 > (37 : Int) := by omega

theorem rankReversal : (80 : Int) < 84 ∧ (84 : Int) > 80 ∧ (80 : Int) > 55 := by decide

#print axioms stableOrder
#print axioms pairOrder
#print axioms fourthFault
#print axioms cubicOrder
#print axioms silentViolation
#print axioms allExposures
#print axioms incompatible
#print axioms noReader
#print axioms ranks
#print axioms rankReversal
end Reflexive
