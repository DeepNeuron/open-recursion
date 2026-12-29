import Std

namespace Survival

/- A nonnegative count vector is a stream of individual events.
   Each possible world gives a slot-to-channel dictionary. -/
variable {W X Y : Type} (name : W → Y → X) (v : X → Int)

def score (weight : Y → Int) (events : List Y) : Int :=
  (events.map weight).sum

def Reusable : Prop :=
  ∃ decoder : List Y → Int, ∀ w events,
    decoder events = score (v ∘ name w) events

def Agrees (now : List Y) (old : Int) : Prop :=
  ∀ w, score (v ∘ name w) now = old

-- Edges join alternative names for a single observed slot.
inductive Linked : X → X → Prop where
  | refl (x) : Linked x x
  | edge (a b : W) (j : Y) : Linked (name a j) (name b j)
  | trans {x y z} : Linked x y → Linked y z → Linked x z

def ConstantOnParts : Prop :=
  ∀ x y, Linked name x y → v x = v y

theorem necessary (h : Reusable name v) : ConstantOnParts name v := by
  obtain ⟨decoder, hd⟩ := h
  intro x y link
  induction link with
  | refl => rfl
  | edge a b j =>
    have eq := (hd a [j]).symm.trans (hd b [j])
    simpa [score] using eq
  | trans _ _ ha hb => exact ha.trans hb

theorem same_weights (h : ConstantOnParts name v) (a b : W) :
    v ∘ name a = v ∘ name b :=
  funext fun j => h _ _ (.edge a b j)

-- A single compatible world constructs an additive decoder, even though
-- necessity was proved against arbitrary deterministic decoders.
theorem criterion (a : W) (now : List Y) (old : Int) :
    (Reusable name v ∧ Agrees name v now old) ↔
    (ConstantOnParts name v ∧ score (v ∘ name a) now = old) := by
  constructor
  · exact fun h => ⟨necessary name v h.1, h.2 a⟩
  · rintro ⟨h, fit⟩
    constructor
    · refine ⟨score (v ∘ name a), ?_⟩
      intro w events
      rw [same_weights name v h a w]
    · intro w
      rw [same_weights name v h w a]
      exact fit

theorem restrict_worlds {U : Type} (f : U → W) (now : List Y) (old : Int)
    (reuse : Reusable name v) (fit : Agrees name v now old) :
    Reusable (name ∘ f) v ∧ Agrees (name ∘ f) v now old := by
  obtain ⟨decoder, hd⟩ := reuse
  exact ⟨⟨decoder, fun u => hd (f u)⟩, fun u => fit (f u)⟩

-- With two independently readable totals, even arbitrary changes permit
-- a nonzero post hoc fit. Existence alone cannot certify a conserved law.
theorem post_hoc (x y : Int) :
    ∃ a b : Int, (a ≠ 0 ∨ b ≠ 0) ∧ a*x + b*y = 0 := by
  by_cases hx : x = 0
  · exact ⟨1, 0, Or.inl (by decide), by simp [hx]⟩
  · exact ⟨y, -x, Or.inr (by omega), by rw [Int.neg_mul, Int.mul_comm y x]; omega⟩

namespace Pairs

inductive Channel where | A | B | C | D
open Channel
abbrev World := Bool × Bool

def wiring (w : World) : Channel → Channel
  | A => if w.1 then B else A
  | B => if w.1 then A else B
  | C => if w.2 then D else C
  | D => if w.2 then C else D

def old (f : Channel → Int) := 10*f A + 10*f B + 20*f C + 22*f D
def readout (f : Channel → Int) := 11*f A + 11*f B + 19*f C + 21*f D
def Fits (w : World) (f : Channel → Int) := readout (f ∘ wiring w) = old f

theorem truth (f : Channel → Int) :
    (∀ w, Fits w f) ↔ f C = f D ∧ f A + f B = 2*f C := by
  constructor
  · intro h
    have u := h (false, false)
    have t := h (false, true)
    simp [Fits, readout, old, wiring] at u t
    omega
  · intro h w
    rcases w with ⟨_|_, _|_⟩ <;> simp [Fits, readout, old, wiring] <;> omega

theorem replay (f : Channel → Int) :
    Reusable wiring f ↔ f A = f B ∧ f C = f D := by
  constructor
  · intro h
    have p := necessary wiring f h
    exact ⟨p _ _ (.edge (false, false) (true, false) A),
           p _ _ (.edge (false, false) (false, true) C)⟩
  · rintro ⟨ab, cd⟩
    refine ⟨score f, ?_⟩
    intro w events
    have eq : f ∘ wiring w = f := by
      funext j
      rcases w with ⟨_|_, _|_⟩ <;> cases j <;> simp [wiring, ab, cd]
    rw [eq]

theorem only_total (f : Channel → Int) :
    ((∀ w, Fits w f) ∧ Reusable wiring f) ↔
    (f A = f B ∧ f B = f C ∧ f C = f D) := by
  rw [truth, replay]
  omega

-- Knowing the C/D orientation settles every current equation.
theorem one_probe (u w : World) (h : u.2 = w.2) (f : Channel → Int) :
    Fits u f ↔ Fits w f := by
  rcases u with ⟨_|_, _|_⟩ <;> rcases w with ⟨_|_, _|_⟩ <;>
    simp_all [Fits, readout, old, wiring] <;> omega

def cd : Channel → Int | C => 1 | D => -1 | _ => 0
def ab : Channel → Int | A => 1 | B => -1 | _ => 0

theorem hidden_cd : Fits (false, false) cd ∧ ¬ Fits (false, true) cd := by
  simp [Fits, readout, old, wiring, cd]

theorem hidden_ab :
    (∀ w, Fits w ab) ∧
    score (ab ∘ wiring (false, false)) [A] = 1 ∧
    score (ab ∘ wiring (true, false)) [A] = -1 := by
  rw [truth]
  decide

-- Each allowed permutation is its own inverse. A marker on channel i
-- is therefore observed at slot wiring w i.
theorem marker (w : World) (i : Channel) : wiring w (wiring w i) = i := by
  rcases w with ⟨_|_, _|_⟩ <;> cases i <;> rfl

def Settles (u w : World) :=
  (∀ f, Fits u f ↔ Fits w f) ∧
  (∀ f, Fits u f → ∀ events, score (f ∘ wiring u) events = score (f ∘ wiring w) events)

theorem probe_C (u w : World) (h : wiring u C = wiring w C) :
    ∀ f, Fits u f ↔ Fits w f := by
  apply one_probe
  rcases u with ⟨_|_, _|_⟩ <;> rcases w with ⟨_|_, _|_⟩ <;> first | rfl | contradiction

theorem one_insufficient (i : Channel) :
    ∃ u w, wiring u i = wiring w i ∧ ¬ Settles u w := by
  have changeCD : ¬ Settles (false, false) (false, true) :=
    fun h => hidden_cd.2 ((h.1 cd).mp hidden_cd.1)
  have changeAB : ¬ Settles (false, false) (true, false) := by
    intro h
    have conflict := h.2 ab (hidden_ab.1 _) [A]
    rw [hidden_ab.2.1, hidden_ab.2.2] at conflict
    contradiction
  cases i with
  | A | B => exact ⟨(false, false), (false, true), rfl, changeCD⟩
  | C | D => exact ⟨(false, false), (true, false), rfl, changeAB⟩

theorem two_suffice (u w : World) (ha : wiring u A = wiring w A)
    (hc : wiring u C = wiring w C) : Settles u w := by
  have h : u = w := by
    rcases u with ⟨_|_, _|_⟩ <;> rcases w with ⟨_|_, _|_⟩ <;> first | rfl | contradiction
  subst w
  exact ⟨fun _ => Iff.rfl, fun _ _ _ => rfl⟩

end Pairs
#print axioms necessary
#print axioms same_weights
#print axioms criterion
#print axioms restrict_worlds
#print axioms post_hoc
#print axioms Pairs.truth
#print axioms Pairs.replay
#print axioms Pairs.only_total
#print axioms Pairs.one_probe
#print axioms Pairs.hidden_cd
#print axioms Pairs.hidden_ab
#print axioms Pairs.marker
#print axioms Pairs.probe_C
#print axioms Pairs.one_insufficient
#print axioms Pairs.two_suffice
end Survival
