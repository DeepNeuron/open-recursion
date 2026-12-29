import Std
namespace Panel

-- Reconstruct one eight-context block for each parity of the schedule.
-- The two blocks are repeated nine times. Begin with every visible
-- provisional answer wrong. The theorem below accounts for corrections.
structure Device where
  visible : Bool
  ask : Bool
  left : Bool
  right : Bool
  cheapAsk : Bool

def block (even : Bool) : List Device :=
  [⟨true,false,true,true,even⟩, ⟨true,true,false,false,!even⟩,
   ⟨false,true,false,false,even⟩, ⟨false,false,true,false,!even⟩,
   ⟨false,false,false,true,even⟩, ⟨false,false,false,false,!even⟩,
   ⟨false,true,even,!even,true⟩, ⟨false,true,even,!even,false⟩]

def scores (d : Device) (rightGuess : Bool) : List Int :=
  let source := fun (useful cheap : Bool) =>
    (if d.visible || useful then (6 : Int) else 0) - (if cheap then 1 else 3)
  [if d.visible then (if rightGuess then 6 else -10) else -2,
    source d.ask d.cheapAsk, source d.left (!d.cheapAsk), source d.right (!d.cheapAsk), 0]

def optimum (s : List Int) := s.foldl max 0

def allCases := block true ++ block false

def baseline : List Int :=
  let totals := allCases.foldl (fun acc d =>
    let vs := scores d false
    List.zipWith (· + ·) acc (vs ++ [optimum vs])) (List.replicate 6 0)
  totals.map (9 * ·)

theorem fixed_and_oracle : baseline = [-576,252,144,144,0,576] := by decide

theorem contribution_of_correct_guess :
    allCases.all (fun d =>
      let bad := scores d false
      let good := scores d true
      good.drop 1 == bad.drop 1 &&
      good[0]?.getD 0 - bad[0]?.getD 0 == (if d.visible then 16 else 0) &&
      optimum good - optimum bad == (if d.visible then 1 else 0)) = true := by decide

theorem best_constant (k : Int) (h : 0 ≤ k) (u : k ≤ 36) :
    -576 + 16*k < 252 ∧ 252 < 576+k := by omega

end Panel
