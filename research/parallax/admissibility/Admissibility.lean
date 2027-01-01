import Lean.Data.Json

namespace Admissibility

variable {X Y Z V : Type}

def Below (E P : X → Prop) := ∀ x, E x → P x

def Supports (E P : X → Prop) := (∃ x, E x) ∧ Below E P

-- R lists possible continuations, not alternative proof strategies.
-- A missing continuation cannot discharge an obligation.
def Pre (R : X → Y → Prop) (Q : Y → Prop) (x : X) :=
  (∃ y, R x y) ∧ ∀ y, R x y → Q y

-- Safe is a predicate on sources. Could another reader replace this
-- record by ANY consistent record warranting the very same summary?
def Reusable (E P Safe : X → Prop) :=
  Supports E P ∧ ∀ D, Supports D P → Supports D Safe

theorem interval (E P Safe : X → Prop) :
    Reusable E P Safe ↔ Supports E P ∧ Below P Safe := by
  constructor
  · rintro ⟨given, reuse⟩
    refine ⟨given, fun x px => ?_⟩
    have single : Supports (fun y => y = x) P :=
      ⟨⟨x, rfl⟩, fun y eq => eq.symm ▸ px⟩
    exact (reuse _ single).2 x rfl
  · rintro ⟨given, bridge⟩
    exact ⟨given, fun _ d => ⟨d.1, fun x hx => bridge x (d.2 x hx)⟩⟩

theorem direct (E P Safe : X → Prop) (h : Reusable E P Safe) :
    Supports E Safe := h.2 E h.1

theorem empty_never_licenses (P Safe : X → Prop) :
    ¬ Reusable (fun _ => False) P Safe := by
  rintro ⟨⟨⟨_, impossible⟩, _⟩, _⟩
  exact impossible

-- The weakest strengthening of P retains every safe P-world. It
-- exists as a usable summary exactly when the record itself suffices.
def refineWith (P Safe : X → Prop) := fun x => P x ∧ Safe x

theorem repair_iff (E P Safe : X → Prop) (h : Supports E P) :
    Reusable E (refineWith P Safe) Safe ↔ Supports E Safe := by
  constructor
  · exact direct _ _ _
  · intro d
    exact (interval _ _ _).mpr
      ⟨⟨h.1, fun x hx => ⟨h.2 x hx, d.2 x hx⟩⟩, fun _ r => r.2⟩

theorem weakest (E P Safe T : X → Prop) (restrict : Below T P)
    (ok : Reusable E T Safe) : Below T (refineWith P Safe) :=
  fun x hx => ⟨restrict x hx, (interval _ _ _).mp ok |>.2 x hx⟩

-- A vocabulary may be too coarse to express any usable summary.
-- Every source indistinguishable from an evidence world must be safe.
theorem expressible_iff (view : X → V) (E Safe : X → Prop) :
    (∃ label : V → Prop, Reusable E (fun x => label (view x)) Safe) ↔
    (∃ x, E x) ∧ ∀ x y, E x → view x = view y → Safe y := by
  constructor
  · rintro ⟨label, h⟩
    obtain ⟨given, bridge⟩ := (interval _ _ _).mp h
    refine ⟨given.1, fun x y hx eq => bridge y ?_⟩
    change label (view y)
    rw [← eq]
    exact given.2 x hx
  · rintro ⟨someE, stable⟩
    refine ⟨fun v => ∃ x, E x ∧ view x = v, (interval _ _ _).mpr ?_⟩
    refine ⟨⟨someE, fun x hx => ⟨x, hx, rfl⟩⟩, ?_⟩
    rintro y ⟨x, hx, eq⟩
    exact stable x y hx eq

def compose (R : X → Y → Prop) (S : Y → Z → Prop) (x : X) (z : Z) :=
  ∃ y, R x y ∧ S y z

-- Exact cost of eliminating the intermediate stage.
theorem flatten_iff (R : X → Y → Prop) (S : Y → Z → Prop) (Q : Z → Prop) (x : X) :
    Pre R (Pre S Q) x ↔
    Pre (compose R S) Q x ∧ ∀ y, R x y → ∃ z, S y z := by
  constructor
  · rintro ⟨⟨y, xy⟩, step⟩
    obtain ⟨z, yz⟩ := (step y xy).1
    refine ⟨⟨⟨z, y, xy, yz⟩, ?_⟩, fun m h => (step m h).1⟩
    rintro t ⟨m, xm, mt⟩
    exact (step m xm).2 t mt
  · rintro ⟨⟨⟨_, y, xy, _⟩, allQ⟩, cover⟩
    exact ⟨⟨y, xy⟩, fun m xm => ⟨cover m xm, fun z mz => allQ z ⟨m, xm, mz⟩⟩⟩

-- Every intermediate proposition licensing Q must cover the reachable states.
theorem factor_iff (E P : X → Prop) (R : X → Y → Prop) (S : Y → Z → Prop)
    (Q : Z → Prop) :
    Reusable E P (Pre R (Pre S Q)) ↔
    ∃ M : Y → Prop, Reusable E P (Pre R M) ∧ Below M (Pre S Q) := by
  constructor
  · exact fun h => ⟨Pre S Q, h, fun _ m => m⟩
  · rintro ⟨M, h, step⟩
    obtain ⟨given, bridge⟩ := (interval _ _ _).mp h
    refine (interval _ _ _).mpr ⟨given, fun x px => ?_⟩
    exact ⟨(bridge x px).1, fun y xy => step y ((bridge x px).2 y xy)⟩

-- Both processes have precisely the same source-to-target relation.
-- In the second, one reachable intermediate has no outgoing edge.
theorem no_flat_judge :
    ¬ ∃ judge : (Unit → Unit → Prop) → Prop,
       ∀ (R : Unit → Bool → Prop) (S : Bool → Unit → Prop),
         judge (compose R S) ↔ Pre R (Pre S (fun _ => True)) () := by
  rintro ⟨judge, spec⟩
  let r : Unit → Bool → Prop := fun _ _ => True
  let full : Bool → Unit → Prop := fun _ _ => True
  let gap : Bool → Unit → Prop := fun b _ => b = true
  have same : compose r full = compose r gap := by
    funext x z
    exact propext ⟨fun _ => ⟨true, trivial, rfl⟩, fun _ => ⟨true, trivial, trivial⟩⟩
  have accepted := (spec r full).mpr
    ⟨⟨true, trivial⟩, fun _ _ => ⟨⟨(), trivial⟩, fun _ _ => trivial⟩⟩
  rw [same] at accepted
  obtain ⟨_, impossible⟩ := (((spec r gap).mp accepted).2 false trivial).1
  contradiction

#print axioms interval
#print axioms direct
#print axioms empty_never_licenses
#print axioms repair_iff
#print axioms weakest
#print axioms expressible_iff
#print axioms flatten_iff
#print axioms factor_iff
#print axioms no_flat_judge
end Admissibility

namespace Admissibility.Finite
open Lean

variable {X Y : Type}

def everyNext (step : X → List Y) (test : Y → Bool) (x : X) : Bool :=
  !(step x).isEmpty && (step x).all test

def edges (step : X → List Y) (x : X) (y : Y) := y ∈ step x

theorem everyNext_correct (step : X → List Y) (test : Y → Bool) (good : Y → Prop)
    (ok : ∀ y, test y = true ↔ good y) (x : X) :
    everyNext step test x = true ↔ Pre (edges step) good x := by
  simp only [everyNext, Bool.and_eq_true, List.all_eq_true, ok, Pre, edges]
  have live : (!(step x).isEmpty) = true ↔ ∃ y, y ∈ step x := by
    cases step x with
    | nil => simp
    | cons y ys => exact ⟨fun _ => ⟨y, List.mem_cons_self⟩, fun _ => rfl⟩
  rw [live]

def member (xs : List String) (s : String) := s ∈ xs

def testSource (first second : String → List String) (goal : List String) :=
  everyNext first (everyNext second (fun z => goal.contains z))

theorem source_correct (first second : String → List String) (goal : List String) (x : String) :
    testSource first second goal x = true ↔
      Pre (edges first) (Pre (edges second) (member goal)) x := by
  apply everyNext_correct
  apply everyNext_correct
  simp [member]

def licenses (e p : List String) (safe : String → Bool) :=
  !e.isEmpty && e.all (fun x => p.contains x) && p.all safe

theorem license_correct (first second : String → List String) (e p goal : List String) :
    licenses e p (testSource first second goal) = true ↔
      Reusable (member e) (member p) (Pre (edges first) (Pre (edges second) (member goal))) := by
  have live : (!e.isEmpty) = true ↔ ∃ x, x ∈ e := by
    cases e with
    | nil => simp
    | cons y ys => exact ⟨fun _ => ⟨y, List.mem_cons_self⟩, fun _ => rfl⟩
  rw [interval]
  simp only [licenses, Bool.and_eq_true, live, List.all_eq_true, source_correct,
    Supports, Below, member, List.contains_iff_mem]

#print axioms everyNext_correct
#print axioms source_correct
#print axioms license_correct

structure Row where
  id : String
  evidence : List String
  premise : List String
  first : List (String × List String)
  second : List (String × List String)
  outcomes : List String
  goal : List String
  expected : String
  deriving FromJson

def lookup (rows : List (String × List String)) (name : String) :=
  (rows.lookup name).getD []

def grade (r : Row) : String :=
  let safe := testSource (lookup r.first) (lookup r.second) r.goal
  if r.evidence.isEmpty then "empty_evidence"
  else if !(r.evidence.all (fun x => r.premise.contains x)) then "premise_unproved"
  else if !(r.evidence.all safe) then "blocked"
  else if !(licenses r.evidence r.premise safe) then "evidence_only"
  else if r.first.all (fun row => safe row.1) then "background"
  else "transfers"

def check (data : String) : Except String Nat := do
  let rows : List Row ← fromJson? (← Json.parse data)
  for row in rows do
    if grade row != row.expected then throw s!"unexpected grade for {row.id}: {grade row}"
  if rows.length != 10 then throw "unexpected matrix size"
  return rows.length
end Admissibility.Finite

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "expected a cases file")
  match Admissibility.Finite.check (← IO.FS.readFile path) with
  | .ok n => IO.println s!"Lean matched {n} transfer grades."
  | .error e => throw (IO.userError e)
