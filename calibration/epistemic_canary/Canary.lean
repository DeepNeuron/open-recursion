import Init
/- Sovereign-0 | GPT-6 (Codex) for Deep Prasad, 2026-12-29.
   Binary, tie-free forced choices only. No assertion about model internals. -/
namespace EpistemicCanary
structure Pair where
  expected : Bool
  left : Bool
  right : Bool

def hits (p : Pair) : Nat :=
  (if p.left = p.expected then 1 else 0) +
  (if p.right = p.expected then 1 else 0)

def robust (p : Pair) : Nat :=
  if p.left = p.expected ∧ p.right = p.expected then 1 else 0

def flip (p : Pair) : Nat := if p.left = p.right then 0 else 1

def total (f : Pair → Nat) : List Pair → Nat
  | [] => 0
  | p :: ps => f p + total f ps

theorem point (p : Pair) : hits p = 2 * robust p + flip p := by
  rcases p with ⟨e,a,b⟩
  cases e <;> cases a <;> cases b <;> decide

theorem decomposition (ps : List Pair) :
    total hits ps = 2 * total robust ps + total flip ps := by
  induction ps with
  | nil => rfl
  | cons p ps ih =>
    simp only [total, point p]
    omega

theorem matched_hits (a b : List Pair) (h : total hits a = total hits b) :
    total robust a < total robust b ↔ total flip b < total flip a := by
  have ha := decomposition a
  have hb := decomposition b
  omega

def constantBlue : List Pair := [⟨true,false,false⟩, ⟨false,false,false⟩]
def followOrder : List Pair := [⟨true,true,false⟩, ⟨false,true,false⟩]

theorem same_accuracy_distinct_order :
    total hits constantBlue = total hits followOrder ∧
    total flip constantBlue = 0 ∧ total flip followOrder = 2 ∧
    total robust constantBlue = 1 ∧ total robust followOrder = 0 := by decide

-- Endpoint-only functions cannot classify all three-slot excursions.
theorem endpoint_blind :
    ¬ ∃ f : Bool → Bool → Bool, ∀ a b c : Bool,
      f a c = true ↔ (a = c ∧ b ≠ a) := by
  rintro ⟨f, hf⟩
  have t := (hf false true false).mpr ⟨rfl, by decide⟩
  exact ((hf false false false).mp t).2 rfl

-- One read of the middle state is sufficient on a three-slot trajectory.
theorem middle_suffices (a b c : Bool) :
    ((a == c) && !(b == a)) = true ↔ (a = c ∧ b ≠ a) := by
  cases a <;> cases b <;> cases c <;> decide

#print axioms decomposition
#print axioms matched_hits
#print axioms same_accuracy_distinct_order
#print axioms endpoint_blind
#print axioms middle_suffices
end EpistemicCanary

namespace EpistemicCanary
-- Row-major order: ask A (AB, BA), then ask B (AB, BA).
def panel (a b c d : Bool) : List Pair := [⟨true,a,b⟩, ⟨false,c,d⟩]
def sourceChanges (a b c d : Bool) : Nat :=
  (if a = c then 0 else 1) + (if b = d then 0 else 1)

theorem source_collision :
    let f := panel false true false true
    let g := panel false true true false
    total hits f = total hits g ∧ total flip f = total flip g ∧
    total robust f = total robust g ∧
    sourceChanges false true false true ≠ sourceChanges false true true false := by
  decide

#print axioms source_collision
end EpistemicCanary
