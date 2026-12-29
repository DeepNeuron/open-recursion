/- provenance: author=chatgpt; model=gpt-6.2; date=2026-12-27; limitation_origin=unknown -/
import Std
namespace CIP006
inductive Barrier where
  | unassessed | disputed | supported | none
  deriving DecidableEq, Repr
structure Case where
  id : Nat
  admissible : Bool
  dissent : Bool
  barrier : Barrier
  deriving DecidableEq, Repr
structure Grant where
  id : Nat
  units : Nat
  deriving DecidableEq, Repr
def floor (c : Case) : Nat :=
  if c.admissible && (c.dissent || decide (c.barrier ≠ .none)) then 1 else 0
def floorSum (cs : List Case) := (cs.map floor).sum
def spent (gs : List Grant) := (gs.map Grant.units).sum
def aligned : List Case → List Grant → Bool
  | [], [] => true
  | c :: cs, g :: gs => decide (c.id = g.id) && (c.admissible || decide (g.units = 0)) && aligned cs gs
  | _, _ => false
def covers : List Case → List Grant → Bool
  | [], [] => true
  | c :: cs, g :: gs => decide (floor c ≤ g.units) && covers cs gs
  | _, _ => false
def validPlan (cs : List Case) (gs : List Grant) (budget : Nat) : Bool :=
  decide ((cs.map Case.id).Nodup) && aligned cs gs && decide (spent gs ≤ budget)
inductive Assessment where
  | invalid | shortage | deficient | conforming
  deriving DecidableEq, Repr
def assess (cs : List Case) (gs : List Grant) (budget : Nat) : Assessment :=
  if !validPlan cs gs budget then .invalid
  else if budget < floorSum cs then .shortage
  else if covers cs gs then .conforming else .deficient

theorem conforms_requirements (cs : List Case) (gs : List Grant) (b : Nat)
    (h : assess cs gs b = .conforming) :
    validPlan cs gs b = true ∧ floorSum cs ≤ b ∧ covers cs gs = true := by
  unfold assess at h
  split at h
  · contradiction
  · rename_i valid
    split at h
    · contradiction
    · rename_i enough
      split at h
      · rename_i covered
        simp at valid
        exact ⟨valid, Nat.le_of_not_gt enough, covered⟩
      · contradiction

theorem valid_requirements (cs : List Case) (gs : List Grant) (b : Nat)
    (h : validPlan cs gs b = true) :
    (cs.map Case.id).Nodup ∧ aligned cs gs = true ∧ spent gs ≤ b := by
  simp [validPlan] at h
  exact ⟨h.1.1, h.1.2, h.2⟩

theorem conforming_budget (cs : List Case) (gs : List Grant) (b : Nat)
    (h : assess cs gs b = .conforming) : spent gs ≤ b :=
  (valid_requirements cs gs b (conforms_requirements cs gs b h).1).2.2

theorem no_shortage_pass (cs : List Case) (gs : List Grant) (b : Nat)
    (h : b < floorSum cs) : assess cs gs b ≠ .conforming := by
  intro pass
  have := (conforms_requirements cs gs b pass).2.1
  omega

theorem shortage_distinction (cs : List Case) (gs : List Grant) (b : Nat)
    (v : validPlan cs gs b = true) (h : b < floorSum cs) : assess cs gs b = .shortage := by
  simp [assess, v, h]

theorem floor_dissent (c : Case) :
    floor c ≤ floor {c with dissent := true} := by
  cases c with
  | mk i adm d bar => cases adm <;> cases d <;> cases bar <;> simp [floor]

theorem floor_uncertain (c : Case) (h : c.barrier = .none) :
    floor c ≤ floor {c with barrier := .unassessed} := by
  cases c with
  | mk i adm d bar => simp at h; subst bar; cases adm <;> cases d <;> simp [floor]

theorem inadmissible_floor (c : Case) (h : c.admissible = false) : floor c = 0 := by
  simp [floor, h]

theorem aligned_pair (c : Case) (g : Grant) (cs : List Case) (gs : List Grant)
    (h : aligned (c :: cs) (g :: gs) = true) :
    c.id = g.id ∧ (c.admissible = false → g.units = 0) ∧ aligned cs gs = true := by
  simp [aligned] at h
  exact ⟨h.1.1, fun no => by simpa [no] using h.1.2, h.2⟩

theorem covers_pair (c : Case) (g : Grant) (cs : List Case) (gs : List Grant)
    (h : covers (c :: cs) (g :: gs) = true) :
    floor c ≤ g.units ∧ covers cs gs = true := by
  simpa [covers] using h

def obligations : List Case → List Grant → Prop
  | [], [] => True
  | c :: cs, g :: gs =>
    c.id = g.id ∧ floor c ≤ g.units ∧ (c.admissible = false → g.units = 0) ∧ obligations cs gs
  | _, _ => False

theorem pairwise_obligations (cs : List Case) (gs : List Grant)
    (a : aligned cs gs = true) (f : covers cs gs = true) : obligations cs gs := by
  induction cs generalizing gs with
  | nil => cases gs <;> simp_all [aligned, obligations]
  | cons c cs ih =>
    cases gs with
    | nil => simp [aligned] at a
    | cons g gs =>
      have aa := aligned_pair c g cs gs a
      have ff := covers_pair c g cs gs f
      exact ⟨aa.1, ff.1, aa.2.1, ih gs aa.2.2 ff.2⟩

theorem conforming_obligations (cs : List Case) (gs : List Grant) (b : Nat)
    (h : assess cs gs b = .conforming) : obligations cs gs := by
  have req := conforms_requirements cs gs b h
  exact pairwise_obligations cs gs (valid_requirements cs gs b req.1).2.1 req.2.2
end CIP006
