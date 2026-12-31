import Std

/-! Minimax acquisition of exact observations. An admissible decision tree
may query any listed observation at each node. All answers are truthful
and refer to the same fixed world. No distribution is assumed. -/
namespace Evidence

abbrev Answer := Fin 3
def answers : List Answer := [0, 1, 2]

theorem exhaustive (a : Answer) : a ∈ answers := by
  have : ∀ i : Fin 3, i ∈ answers := by decide
  exact this a

variable {W Q : Type}

inductive Tree (Q : Type) where
  | leaf (label : Nat)
  | ask (question : Q) (next : Answer → Tree Q)

/-- At every node only worlds compatible with the transcript remain. -/
def branch (read : Q → W → Answer) (xs : List W) (q : Q) (a : Answer) :=
  xs.filter fun w => read q w == a

def valid (menu : List Q) (read : Q → W → Answer) (goal : W → Nat) :
    Nat → List W → Tree Q → Prop
  | _, xs, .leaf y => ∀ w ∈ xs, goal w = y
  | 0, _, .ask .. => False
  | d+1, xs, .ask q next =>
    q ∈ menu ∧ ∀ a, valid menu read goal d (branch read xs q a) (next a)

def uniform (goal : W → Nat) : List W → Bool
  | [] => true
  | x :: xs => xs.all fun y => goal y == goal x

theorem uniform_iff (goal : W → Nat) (xs : List W) :
    uniform goal xs = true ↔ ∃ y, ∀ w ∈ xs, goal w = y := by
  cases xs with
  | nil => simp [uniform]
  | cons x xs =>
    simp only [uniform, List.all_eq_true, beq_iff_eq]
    constructor
    · intro h
      exact ⟨goal x, by simpa using h⟩
    · rintro ⟨y, hy⟩ w hw
      exact (hy w (by simp [hw])).trans (hy x (by simp)).symm

variable (menu : List Q) (read : Q → W → Answer) (goal : W → Nat)

def can : Nat → List W → Bool
  | 0, xs => uniform goal xs
  | d+1, xs => uniform goal xs || menu.any fun q =>
    answers.all fun a => can d (branch read xs q a)

/-- Includes arbitrary adaptive strategies, repeated questions and early stops. -/
theorem can_iff (d : Nat) (xs : List W) :
    can menu read goal d xs = true ↔ ∃ t, valid menu read goal d xs t := by
  induction d generalizing xs with
  | zero =>
    rw [can, uniform_iff]
    constructor
    · rintro ⟨y, h⟩
      exact ⟨.leaf y, by simpa [valid] using h⟩
    · rintro ⟨(_ | _), h⟩
      · exact ⟨_, by simpa [valid] using h⟩
      · simp [valid] at h
  | succ d ih =>
    simp only [can, Bool.or_eq_true, uniform_iff, List.any_eq_true, List.all_eq_true, ih]
    constructor
    · rintro (⟨y, h⟩ | ⟨q, hq, hs⟩)
      · exact ⟨.leaf y, by simpa [valid] using h⟩
      · let next := fun a => Classical.choose (hs a (exhaustive a))
        refine ⟨.ask q next, ?_⟩
        rw [valid]
        exact ⟨hq, fun a => Classical.choose_spec (hs a (exhaustive a))⟩
    · rintro ⟨t, ht⟩
      cases t with
      | leaf y => exact Or.inl ⟨y, by simpa [valid] using ht⟩
      | ask q next =>
        rw [valid] at ht
        exact Or.inr ⟨q, ht.1, fun a _ => ⟨next a, ht.2 a⟩⟩

def optimal (xs : List W) (d : Nat) : Bool :=
  can menu read goal d xs && (List.range d).all fun k => !can menu read goal k xs

theorem optimal_iff (xs : List W) (d : Nat) :
    optimal menu read goal xs d = true ↔
      (∃ t, valid menu read goal d xs t) ∧
      ∀ k < d, ¬ ∃ t, valid menu read goal k xs t := by
  simp only [optimal, Bool.and_eq_true, List.all_eq_true, List.mem_range,
    Bool.not_eq_true', ← can_iff, Bool.not_eq_true]

namespace Panel
-- 0 checklist, 1 sign-off, 2 known unrelated. Bit 3*a+b denotes (a,b).
abbrev World := Answer × Answer
def worlds := answers.flatMap fun a => answers.map fun b => (a, b)
def family (mask : Nat) := worlds.filter fun w => mask.testBit (3*w.1.val + w.2.val)
abbrev Question := Bool × Option Answer

def exactRoles : List Question := [(false, none), (true, none)]
def binary : List Question :=
  [false, true].flatMap fun side => answers.map fun role => (side, some role)

def observe (q : Question) (w : World) : Answer :=
  let actual := if q.1 then w.2 else w.1
  match q.2 with
  | none => actual
  | some role => if actual = role then 1 else 0

-- Binding only asks which ID is the sign-off if coverage holds.
def target (bind : Bool) (w : World) : Nat :=
  if w = (0, 1) then 1 else if w = (1, 0) then (if bind then 2 else 1) else 0

def minimum (qs : List Question) (bind : Bool) (xs : List World) : Option Nat :=
  (List.range 4).find? (optimal qs observe (target bind) xs)

theorem minimum_spec (qs : List Question) (bind : Bool) (xs : List World) (d : Nat)
    (h : minimum qs bind xs = some d) :
    (∃ t, valid qs observe (target bind) d xs t) ∧
    ∀ k < d, ¬ ∃ t, valid qs observe (target bind) k xs t :=
  (optimal_iff qs observe (target bind) xs d).mp (List.find?_some h)

-- Columns are coverage exact, coverage binary, binding exact, binding binary.
-- Count the five profiles and keep a sixth counter for any other result.
def summarize (counts : Nat × Nat × Nat × Nat × Nat × Nat) (mask : Nat) :=
  let xs := family mask
  let (a,b,c,d,e,unexpected) := counts
  if uniform (target false) xs then counts else
    match minimum exactRoles false xs, minimum binary false xs,
        minimum exactRoles true xs, minimum binary true xs with
    | some 1, some 1, some 1, some 1 => (a+1,b,c,d,e,unexpected)
    | some 1, some 1, some 1, some 2 => (a,b+1,c,d,e,unexpected)
    | some 2, some 2, some 2, some 2 => (a,b,c+1,d,e,unexpected)
    | some 2, some 2, some 2, some 3 => (a,b,c,d+1,e,unexpected)
    | some 2, some 3, some 2, some 3 => (a,b,c,d,e+1,unexpected)
    | _, _, _, _ => (a,b,c,d,e,unexpected+1)

set_option maxRecDepth 8192 in
set_option maxHeartbeats 8000000 in
theorem counts :
    (List.range 512).foldl summarize (0,0,0,0,0,0) = (110,13,250,2,6,0) := by
  decide +kernel

end Panel
end Evidence

open Evidence Evidence.Panel in
def main : IO Unit := do
  for mask in [1:512] do
    let xs := family mask
    if !uniform (target false) xs then
      let mut out := toString mask
      for bind in [false, true] do
        for qs in [exactRoles, binary] do
          let some d := minimum qs bind xs | throw (IO.userError "unresolved")
          out := out ++ "," ++ toString d
      IO.println out
