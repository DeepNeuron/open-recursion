import Std

/- Arbitrary finite CNOT sequences on the original seven wires.
   A wide fault may replace the two post-gate bits. Keeping either or
   both unchanged is legal because the budget is at most one fault. -/
namespace Obstruction
abbrev Site := Fin 7
abbrev Word := Site → Bool
structure Gate where
  c : Site
  t : Site
  different : c ≠ t

def touch (g : Gate) (i : Site) := i = g.c ∨ i = g.t
def step (g : Gate) (x : Word) : Word := fun i =>
  if i = g.t then x g.c ^^ x g.t else x i
def run (gs : List Gate) (x : Word) := gs.foldl (fun z g => step g z) x
def near (x y : Word) (k : Site) := ∀ i, i ≠ k → x i = y i
def wide (g : Gate) (x y : Word) := ∀ i, ¬touch g i → x i = y i

-- Grant the observer even the entire terminal word. A collision persists
-- under any choice of retained channels.
inductive Possible : List Gate → Word → Word → Prop
  | read {x y : Word} (k : Site) (h : near x y k) : Possible [] x y
  | later {g gs x y} (h : Possible gs (step g x) y) : Possible (g :: gs) x y
  | now {g gs x z} (h : wide g (step g x) z) : Possible (g :: gs) x (run gs z)

-- The first gate touching k can simulate a changed input at k. If there
-- is no such gate the readout flip alone suffices.
theorem simulate (gs : List Gate) (x y : Word) (k : Site) (h : near x y k) :
    Possible gs x (run gs y) := by
  induction gs generalizing x y with
  | nil => exact Possible.read k h
  | cons g gs ih =>
    change Possible (g :: gs) x (run gs (step g y))
    by_cases used : touch g k
    · apply Possible.now
      intro i hi
      have ne : i ≠ k := fun e => hi (e.symm ▸ used)
      have nt : i ≠ g.t := fun e => hi (Or.inr e)
      simp [step, nt, h i ne]
    · apply Possible.later
      apply ih
      intro i hi
      have nc : g.c ≠ k := fun e => used (Or.inl e.symm)
      have nt : g.t ≠ k := fun e => used (Or.inr e.symm)
      simp [step, h g.c nc, h g.t nt, h i hi]

def one (c : Site) : Word := fun i => decide (i = c)
def two (t k : Site) : Word := fun i => decide (i = t ∨ i = k)
def col (i : Site) := i.val + 1

def allSites : List Site := [0,1,2,3,4,5,6]

theorem member (i : Site) : i ∈ allSites := by
  change (i : Fin 7) ∈ ([0,1,2,3,4,5,6] : List (Fin 7))
  simp [Fin.ext_iff]
  omega

theorem third : ∀ c t : Fin 7, c ≠ t →
    ∃ k : Fin 7, k ≠ c ∧ k ≠ t ∧ col c = col t ^^^ col k := by
  have aux : ∀ c ∈ allSites, ∀ t ∈ allSites, c ≠ t →
      ∃ k ∈ allSites, k ≠ c ∧ k ≠ t ∧ col c = col t ^^^ col k := by decide
  intro c t h
  obtain ⟨k, _, he⟩ := aux c (member c) t (member t) h
  exact ⟨k, he⟩

-- Both inputs use the allowed zero preparation word. The singleton
-- and doubleton have identical ORIGINAL syndrome.
theorem first_gate (g : Gate) (gs : List Gate) :
    ∃ k : Site, k ≠ g.c ∧ k ≠ g.t ∧ col g.c = col g.t ^^^ col k ∧
    ∃ z : Word, Possible (g :: gs) (one g.c) z ∧ Possible (g :: gs) (two g.t k) z := by
  obtain ⟨k, nc, nt, hs⟩ := third g.c g.t g.different
  refine ⟨k,nc,nt,hs,run gs (one g.t),?_,?_⟩
  · apply Possible.now
    intro i hi
    have a : i ≠ g.c := fun e => hi (Or.inl e)
    have b : i ≠ g.t := fun e => hi (Or.inr e)
    simp [step, one, a, b]
  · apply Possible.later
    apply simulate gs _ _ k
    intro i hi
    simp [step, two, one, hi, g.different, Ne.symm nc]

#print axioms simulate
#print axioms third
#print axioms first_gate
end Obstruction
