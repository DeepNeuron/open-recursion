import Bounds
namespace Intervention

def wires (a b c d : Port) (i : Port) : Port :=
  match i.val with
  | 0 => a
  | 1 => b
  | 2 => c
  | _ => d

/-- Bit 0 is A. A list of residuals is written most recent first in Lean. -/
def first : Probe := ⟨3,wires 0 1 2 3,by decide⟩
def second : Probe := ⟨5,wires 0 1 3 2,by decide⟩
def third : Probe := ⟨6,wires 3 0 2 1,by decide⟩
def fourth : List Nat → Probe
  | [2,4,8] | [8,2,4] => ⟨9,wires 1 0 2 3,by decide⟩
  | [2,0,0] | [8,0,0] => ⟨9,wires 1 2 0 3,by decide⟩
  | [0,2,0] | [0,4,0] | [0,0,12] | [8,4,0] => ⟨10,wires 0 1 3 2,by decide⟩
  | _ => ⟨12,wires 1 0 2 3,by decide⟩

def adaptive : Plan := [fun _ => first, fun _ => second, fun _ => third, fourth]
def batch : List Probe := [
  ⟨3,wires 1 2 3 0,by decide⟩, ⟨5,wires 1 3 2 0,by decide⟩,
  ⟨9,wires 0 2 1 3,by decide⟩, ⟨3,wires 1 2 0 3,by decide⟩,
  ⟨10,wires 1 0 2 3,by decide⟩]

def reports (w : World) (q : Probe) : List Nat :=
  [clean q w.1,clean q w.1 ^^^ bit w.2]

def clash (w u : World) : Plan → List Nat → Bool
  | [], _ => true
  | f :: fs, h => (reports w (f h)).any fun y =>
      (reports u (f h)).contains y && clash w u fs (y :: h)

theorem clash_iff (w u : World) (p : Plan) (h : List Nat) :
    clash w u p h = true ↔ together accepts w u p h := by
  induction p generalizing h with
  | nil => simp [clash,together]
  | cons f fs ih =>
    rw [clash,together]
    simp only [List.any_eq_true,Bool.and_eq_true,List.contains_iff_mem,ih]
    simp [reports,accepts,and_or_left,or_and_right]

def separatesAt (p : Plan) (a b : Link) : Prop :=
  ∀ i j : Port, clash (a,i) (b,j) p [] = false
instance (p : Plan) (a b : Link) : Decidable (separatesAt p a b) := by
  unfold separatesAt
  infer_instance

def verified (p : Plan) := ∀ a b : Link, a < b → separatesAt p a b
instance (p : Plan) : Decidable (verified p) := by unfold verified; infer_instance

theorem symm (p : Plan) (w u : World) (h : List Nat)
    (x : together accepts w u p h) : together accepts u w p h := by
  induction p generalizing h with
  | nil => trivial
  | cons f fs ih =>
    obtain ⟨y,a,b,t⟩ := x
    exact ⟨y,b,a,ih _ t⟩

theorem sufficient {p : Plan} (h : verified p) : solves p := by
  rintro ⟨a,i⟩ ⟨b,j⟩ both
  change a=b
  rcases Nat.lt_trichotomy a.val b.val with small|eq|big
  · have bad := (clash_iff _ _ _ _).mpr both
    rw [h a b small i j] at bad
    contradiction
  · exact Fin.ext eq
  · have bad := (clash_iff _ _ _ _).mpr (symm _ _ _ _ both)
    rw [h b a big j i] at bad
    contradiction

set_option maxHeartbeats 6000000
set_option maxRecDepth 4096
theorem adaptive_ok : solves adaptive := sufficient (by decide +kernel)
theorem fixed_ok : solves (fixed batch) := sufficient (by decide +kernel)

theorem optimal :
    (solves adaptive ∧ adaptive.length = 4 ∧ ∀ p, solves p → 4 ≤ p.length) ∧
    (solves (fixed batch) ∧ batch.length = 5 ∧ ∀ qs, solves (fixed qs) → 5 ≤ qs.length) :=
  ⟨⟨adaptive_ok,rfl,adaptive_lower⟩,fixed_ok,rfl,fixed_lower⟩

end Intervention
#print axioms Intervention.criterion
#print axioms Intervention.fixed_wiring
#print axioms Intervention.optimal
