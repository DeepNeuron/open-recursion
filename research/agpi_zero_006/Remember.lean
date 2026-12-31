import Std

namespace Remember

-- All unordered pairs of distinct indices, including repeated labels.
def pairs : List α → List (α × α)
  | [] => []
  | x :: xs => xs.map (fun y => (x,y)) ++ pairs xs

-- Each row contains a reading and the required action.
abbrev Row := Nat × Nat

def kind (x y : Row) :=
  2 * (x.1 == y.1).toNat + (x.2 == y.2).toNat

def frequency (xs : List Row) (x : Row) :=
  (xs.filter (fun z => z.2 == x.2)).length

def trigger (xs : List Row) (mask : Nat) (rich : Bool) : Bool :=
  (pairs xs).any fun (x,y) =>
    let extra := rich && (frequency xs x == frequency xs y)
    mask.testBit (kind x y + 4 * extra.toNat)

def failed : List Row := [(0,0),(0,1),(1,0),(2,1)]
def passed : List Row := [(0,0),(1,1),(0,0),(2,1)]

def fits (rich : Bool) (mask : Nat) :=
  trigger failed mask rich && !(trigger passed mask rich)

theorem identified : (List.range 16).filter (fits false) = [4] := by decide +kernel

theorem oneExample :
    ((List.range 16).filter (fun m => trigger failed m false)).length = 14 ∧
    (List.range 16).filter (fun m => !(trigger passed m false)) = [0,4] := by
  decide +kernel

-- With class frequency available, masks 64 and 68 agree on both
-- experiences. Only 68 also catches the unequal-frequency collision.
def telescope : List Row := [(0,0),(1,0),(2,0),(3,0),(1,1)]
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000
theorem ambiguity :
    (List.range 256).filter (fits true) = List.range' 64 16 ∧
    fits true 64 = true ∧ fits true 68 = true ∧
    trigger telescope 64 true = false ∧ trigger telescope 68 true = true := by
  decide +kernel

theorem maskMeaning (x y : Row) :
    (4 : Nat).testBit (kind x y) = true ↔ x.1 = y.1 ∧ x.2 ≠ y.2 := by
  have eq (a b : Nat) : (a == b) = decide (a = b) := by apply Bool.eq_iff_iff.mpr; simp
  simp only [kind, eq]
  by_cases a : x.1 = y.1 <;> by_cases b : x.2 = y.2 <;>
    simp [a, b] <;> decide

-- Abstract calibration model. The actual row is in the table. Each
-- decoder returns an action represented among that reading's rows.
structure Instrument (W R A : Type) where
  read : W → R
  decode : R → A

variable {W R A : Type}

def predicts (p : Instrument W R A) (w : W) := p.decode (p.read w)
def represented (act : W → A) (p : Instrument W R A) :=
  ∀ w, ∃ u, p.read u = p.read w ∧ predicts p w = act u
def veto (act : W → A) (p : Instrument W R A) :=
  ∃ x y, p.read x = p.read y ∧ act x ≠ act y

theorem safeIff (act : W → A) (p : Instrument W R A) (rep : represented act p) :
    ¬ veto act p ↔ ∀ w, predicts p w = act w := by
  constructor
  · intro ok w
    obtain ⟨u,read,out⟩ := rep w
    rw [out]
    exact Classical.byContradiction fun h => ok ⟨u,w,read,h⟩
  · intro good h
    obtain ⟨x,y,read,diff⟩ := h
    apply diff
    rw [← good x, ← good y]
    simp [predicts, read]

-- Order the two candidates by the baseline first. The alternative can
-- replace the first precisely when the first is vetoed and the other is safe.
open Classical in
noncomputable def select (act : W → A) (base other : Instrument W R A) :=
  if veto act base ∧ ¬ veto act other then other else base

theorem noRegression (act : W → A) (base other : Instrument W R A)
    (rep : represented act other) (w : W) (good : predicts base w = act w) :
    predicts (select act base other) w = act w := by
  unfold select
  split
  · rename_i h
    exact (safeIff act other rep).mp h.2 w
  · exact good

theorem fallback (act : W → A) (base other : Instrument W R A)
    (blocked : veto act other) : select act base other = base := by
  simp [select, blocked]

-- A changed row-to-reading map can reverse the guarantee.
def old : Instrument Bool Bool Bool := ⟨fun _ => false, id⟩
def alternative : Instrument Bool Bool Bool := ⟨id, id⟩

theorem calibrationMatters :
    select id old alternative = alternative ∧
    old.decode (old.read true) = false ∧
    alternative.decode (alternative.read true) ≠ false := by
  have b : veto id old := ⟨true,false,rfl,by decide⟩
  have s : ¬ veto id alternative := by
    rintro ⟨x,y,h,d⟩
    exact d h
  rw [select, if_pos ⟨b,s⟩]
  exact ⟨rfl, rfl, by decide⟩

#print axioms identified
#print axioms oneExample
#print axioms ambiguity
#print axioms maskMeaning
#print axioms safeIff
#print axioms noRegression
#print axioms fallback
#print axioms calibrationMatters
end Remember

-- Post-registration comparator. Among two fixed decoders, require that
-- every previously correct world stays correct, then prefer a strict gain.
namespace Dominance

variable {W : Type}

def preserves (before after : W → Prop) := ∀ w, before w → after w

open Classical in
noncomputable def choose (base other : W → Prop) :=
  if preserves base other ∧ ¬preserves other base then other else base

theorem optimal (base other : W → Prop) :
    preserves base (choose base other) ∧
    ∀ p, (p = base ∨ p = other) → preserves base p → preserves p (choose base other) := by
  have reflexive (p : W → Prop) : preserves p p := fun _ h => h
  unfold choose
  split
  · rename_i h
    refine ⟨h.1, ?_⟩
    intro p hp _
    rcases hp with rfl | rfl
    · exact h.1
    · exact reflexive _
  · rename_i h
    refine ⟨reflexive _, ?_⟩
    intro p hp good
    rcases hp with rfl | rfl
    · exact reflexive _
    · exact Classical.byContradiction fun bad => h ⟨good,bad⟩

#print axioms optimal
end Dominance
