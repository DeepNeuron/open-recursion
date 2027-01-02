import Std

/- A report is a whole observation, possibly a tuple. No independence,
   probabilities or injectivity of the observation process are assumed. -/
namespace EvidentialCompleteness

variable {O : Type}

-- The two predicates are the possible reports of conforming and failing runs.
def Exact (good bad accept : O → Prop) : Prop :=
  (∀ o, good o → accept o) ∧ (∀ o, bad o → ¬ accept o)

def Separated (good bad : O → Prop) : Prop :=
  ∀ o, good o → ¬ bad o

theorem identifiable_iff (good bad : O → Prop) :
    (∃ accept, Exact good bad accept) ↔ Separated good bad := by
  constructor
  · rintro ⟨_, yes, no⟩ o hg hb
    exact no o hb (yes o hg)
  · intro h
    exact ⟨good, fun _ hg => hg, fun o hb hg => h o hg hb⟩

-- Abstention: the largest supported acceptance region that excludes all bad runs.
def SafePass (good bad : O → Prop) (o : O) : Prop := good o ∧ ¬ bad o

theorem safe_pass_iff (good bad : O → Prop) (o : O) :
    SafePass good bad o ↔
      ∃ accept : O → Prop, accept o ∧ (∀ y, accept y → good y) ∧
        (∀ y, bad y → ¬ accept y) := by
  constructor
  · intro h
    exact ⟨SafePass good bad, h, fun _ a => a.1, fun _ b a => a.2 b⟩
  · rintro ⟨_, ha, supported, sound⟩
    exact ⟨supported o ha, fun b => sound o b ha⟩

-- A projection is sufficient precisely when it never identifies opposite labels.
def image {Y : Type} (f : O → Y) (s : O → Prop) (y : Y) : Prop :=
  ∃ o, s o ∧ f o = y

theorem projection_iff {Y : Type} (f : O → Y) (good bad : O → Prop) :
    (∃ a, Exact (image f good) (image f bad) a) ↔
      ∀ x y, good x → bad y → f x ≠ f y := by
  rw [identifiable_iff]
  constructor
  · intro h x y hx hy eq
    exact h (f y) ⟨x, hx, eq⟩ ⟨y, hy, rfl⟩
  · rintro h _ ⟨x, hx, ex⟩ ⟨y, hy, ey⟩
    exact h x y hx hy (ex.trans ey.symm)

def repeatable (n : Nat) (s : O → Prop) (xs : List O) : Prop :=
  xs.length = n ∧ ∀ x ∈ xs, s x

-- Worst case only: the model permits the same shared output on every run.
theorem finite_retries (good bad : O → Prop) (o : O)
    (hg : good o) (hb : bad o) (n : Nat) :
    ¬ ∃ a, Exact (repeatable n good) (repeatable n bad) a := by
  rw [identifiable_iff]
  have copies (s : O → Prop) (hs : s o) :
      repeatable n s (List.replicate n o) := by
    refine ⟨List.length_replicate, ?_⟩
    intro x hx
    exact (List.mem_replicate.mp hx).2.symm ▸ hs
  intro sep
  exact sep _ (copies good hg) (copies bad hb)

-- Checking the individual faults transfers to a larger family exactly when
-- the added reports also avoid all outputs possible under conformance.
theorem extend_iff (good single joint : O → Prop) (h : Separated good single) :
    Separated good (fun o => single o ∨ joint o) ↔ Separated good joint := by
  constructor
  · intro sep o g j
    exact sep o g (.inr j)
  · intro sep o g b
    exact b.elim (h o g) (sep o g)

-- If we know only that a particular rule rejects the controls, when may we
-- transfer that guarantee to new faults without inspecting the rule itself?
def Rejects (accept reports : O → Prop) : Prop :=
  ∀ o, reports o → ¬ accept o

theorem transfer_iff (controls faults : O → Prop) :
    (∀ accept, Rejects accept controls → Rejects accept faults) ↔
      (∀ o, faults o → controls o) := by
  constructor
  · intro h o hf
    apply Classical.byContradiction
    intro missed
    have rejects : Rejects (fun y => y = o) controls := by
      intro y hc eq
      exact missed (eq ▸ hc)
    exact h _ rejects o hf rfl
  · intro sub a h o hf
    exact h o (sub o hf)

def check (good bad : List Nat) : Bool :=
  good.all fun o => !(bad.contains o)

theorem check_iff (good bad : List Nat) :
    check good bad = true ↔
      ∃ a, Exact (fun o => o ∈ good) (fun o => o ∈ bad) a := by
  rw [identifiable_iff]
  simp [check, Separated]

-- The four receipt rows list fee, signed discount and total in cents.
def correct : Int × Int × Int := (500, -500, 10000)
def first : Int × Int × Int := (0, -500, 9500)
def second : Int × Int × Int := (500, 0, 10500)
def both : Int × Int × Int := (0, 0, 10000)
def total (r : Int × Int × Int) := r.2.2

theorem cancellation :
    total correct ≠ total first ∧ total correct ≠ total second ∧
    correct ≠ both ∧ total correct = total both := by decide

-- Nonempty subsets of four report symbols, ordered by mask.
def symbols (mask : Nat) : List Nat :=
  (List.range 4).filter fun i => mask.testBit i

def masks : List (List Nat) := (List.range 15).map fun i => symbols (i + 1)

end EvidentialCompleteness

open EvidentialCompleteness

def main : IO Unit := do
  for g in masks do
    let mut bits := ""
    for a in masks do
      for b in masks do
        for ab in masks do
          bits := bits.push (if check g (a ++ b ++ ab) then '1' else '0')
    IO.println bits
