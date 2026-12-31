import Std

namespace Environment

variable {T O : Type}

/-- Can the earlier action be decoded from this observation alone? -/
def Reads (act : T → Bool) (obs : T → O) : Prop :=
  ∃ decode : O → Bool, ∀ t, decode (obs t) = act t

theorem separation (act : T → Bool) (obs : T → O) :
    Reads act obs ↔ ∀ i j, obs i = obs j → act i = act j := by
  classical
  constructor
  · rintro ⟨d, h⟩ i j eq
    exact (h i).symm.trans ((congrArg d eq).trans (h j))
  · intro sep
    refine ⟨fun y => decide (∃ t, obs t = y ∧ act t = true), ?_⟩
    intro t
    cases e : act t with
    | true => exact decide_eq_true ⟨t, rfl, e⟩
    | false =>
      apply decide_eq_false
      rintro ⟨i,eq,hi⟩
      have h := sep i t eq
      simp [hi,e] at h

-- Any untested row can copy an opposite action. This obstruction persists
-- with adaptive probes since all previously seen responses stay fixed.
theorem unseen (act : T → Bool) (obs : T → O) (seen : T → Prop)
    (t u : T) (unasked : ¬seen t) (different : act t ≠ act u) :
    ∃ alt : T → O, (∀ i, seen i → alt i = obs i) ∧ ¬ Reads act alt := by
  classical
  let alt := fun i => if i = t then obs u else obs i
  refine ⟨alt, ?_, ?_⟩
  · intro i hi
    have ne : i ≠ t := by rintro rfl; contradiction
    simp [alt, ne]
  · intro good
    exact different ((separation act alt).mp good t u (by simp [alt]))

abbrev Surface := Bool → Bool
def varies (f : T → Surface) (i : Bool) := ∃ a b, f a i ≠ f b i

def score (x y : Surface) : Nat :=
  (if x false = y false then 0 else 1) + (if x true = y true then 0 else 1)

def best (f : T → Surface) (d r : T) :=
  ∀ a b, score (f a) (f b) ≤ score (f d) (f r)

private theorem same (f : T → Surface) (d r : T) (opt : best f d r)
    (i : Bool) (eq : f d i = f r i) (a : T) : f a i = f d i := by
  have ad := opt a d
  have ar := opt a r
  apply Classical.byContradiction
  intro bad
  have bad' : f a i ≠ f r i := fun h => bad (h.trans eq.symm)
  cases i <;> simp only [score, eq, bad, bad', if_true, if_false] at ad ar
  all_goals
    split at ad <;> split at ad <;> split at ar <;> try omega
    rename_i left apart right
    exact apart (left.symm.trans right)

theorem exposes (f : T → Surface) (d r : T) (opt : best f d r) (i : Bool) :
    varies f i ↔ f d i ≠ f r i := by
  constructor
  · rintro ⟨a,b,h⟩ eq
    exact h ((same f d r opt i eq a).trans (same f d r opt i eq b).symm)
  · exact fun h => ⟨d,r,h⟩

/-- The intervention law. A local mark follows its donor, a refresh
    uses the recipient's own state. Ordinary reads take d = r. -/
def transfer (f : T → Surface) (mode : Surface) (d r : T) : Surface :=
  fun i => if mode i then f d i else f r i

theorem passive (f : T → Surface) (mode : Surface) (t : T) :
    transfer f mode t t = f t := by
  funext i
  simp [transfer]

def moved (before after : Surface) : Surface := fun i => before i != after i

theorem detects (f : T → Surface) (d r : T) (opt : best f d r) (mode : Surface)
    (i : Bool) :
    moved (f r) (transfer f mode d r) i = true ↔ mode i = true ∧ varies f i := by
  rw [exposes f d r opt]
  cases h : mode i <;> simp [moved, transfer, h, ne_comm]

def view (f : T → Surface) (k : Surface) (t : T) : Surface :=
  fun i => if k i then f t i else false

def required (act : T → Bool) (f : T → Surface) (k : Surface) :=
  Reads act (view f k) ∧ ∀ i, k i = true →
    ¬Reads act (view f (fun j => if j = i then false else k j))

theorem essential {act : T → Bool} {f : T → Surface} {k : Surface}
    (minimal : required act f k) (i : Bool) (included : k i = true) : varies f i := by
  apply Classical.byContradiction
  intro constant
  apply minimal.2 i included
  apply (separation _ _).mpr
  intro a b eq
  apply (separation _ _).mp minimal.1 a b
  funext j
  by_cases sameIndex : j = i
  · subst j
    have h : f a i = f b i := Classical.byContradiction fun ne => constant ⟨a,b,ne⟩
    simp [view, h]
  · simpa [view, sameIndex] using congrFun eq j

def inside (k mode : Surface) := ∀ i, k i = true → mode i = true

-- All minimal decoders supported by truly carrying surfaces are exactly
-- those supported by the change in this one transplant.
theorem localize {act : T → Bool} {f : T → Surface} {k : Surface}
    (minimal : required act f k) (d r : T) (opt : best f d r) (mode : Surface) :
    inside k (moved (f r) (transfer f mode d r)) ↔ inside k mode := by
  constructor
  · exact fun obs i hi => ((detects f d r opt mode i).mp (obs i hi)).1
  · exact fun h i hi => (detects f d r opt mode i).mpr ⟨h i hi, essential minimal i hi⟩

end Environment

#print axioms Environment.separation
#print axioms Environment.unseen
#print axioms Environment.localize
