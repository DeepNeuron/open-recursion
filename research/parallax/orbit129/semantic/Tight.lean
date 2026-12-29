import Bounds

/-! Tightness of the inequalities used by a certificate, over all six
    natural-valued variables. The unused inequalities are deliberately absent. -/
namespace OrbitCover
open V

abbrev Block := List (V × V)
def first : Block := [(a,b),(c,d),(e,f)]
def second : Block := [(a,c),(b,e),(d,f)]
def straight : Block := [(a,f),(b,d),(c,e)]
def crossed : Block := [(a,d),(b,f),(c,e)]

def tight (w : V → Nat) : Block → Prop
  | [] => True
  | (i,j) :: rest => w i + w j = 2 ∧ tight w rest

def system (third : Block) (w : V → Nat) : Prop :=
  tight w first ∧ tight w second ∧ tight w third

-- Each witness below is its own inverse.
def related (s t u v : Block) : Prop :=
  ∃ p : V → V, (∀ i, p (p i) = i) ∧
    (∀ w, tight w s ↔ tight (w ∘ p) u) ∧
    (∀ w, tight w t ↔ tight (w ∘ p) v)

def keepFirst : V → V
  | c => e | e => c | d => f | f => d | i => i

def keepSecond : V → V
  | d => f | f => d | i => i

theorem every_pair :
    related first second first second ∧
    related first straight first crossed ∧
    related second straight second crossed := by
  refine ⟨⟨id, fun _ => rfl, fun _ => Iff.rfl, fun _ => Iff.rfl⟩, ?_, ?_⟩
  · refine ⟨keepFirst, by intro i; cases i <;> rfl, ?_, ?_⟩ <;>
      intro w <;> simp [tight, first, straight, crossed, Function.comp,
        keepFirst, Nat.add_comm, and_assoc, and_comm, and_left_comm]
  · refine ⟨keepSecond, by intro i; cases i <;> rfl, ?_, ?_⟩ <;>
      intro w <;> simp [tight, second, straight, crossed, Function.comp,
        keepSecond, Nat.add_comm, and_assoc, and_comm, and_left_comm]

theorem straight_iff (w : V → Nat) :
    system straight w ↔
      w a = w d ∧ w a = w e ∧ w b = w c ∧ w b = w f ∧ w a + w b = 2 := by
  simp only [system, tight, first, second, straight]
  constructor
  · intro h
    omega
  · intro h
    simp only [and_true]
    omega

theorem crossed_iff (w : V → Nat) :
    system crossed w ↔ ∀ i, w i = 1 := by
  simp only [system, tight, first, second, crossed]
  constructor
  · intro h i
    cases i <;> omega
  · intro h
    simp [h]

def alternate : V → Nat
  | a | d | e => 0
  | b | c | f => 2

theorem witness : system straight alternate := by
  simp [system, tight, first, second, straight, alternate]

-- A single function carrying every straight solution to a crossed one
-- would have to carry the 0/2 solution to an all-ones assignment.
theorem no_transport :
    ¬ ∃ p : V → V, ∀ w, system straight w → system crossed (w ∘ p) := by
  rintro ⟨p, hp⟩
  have one : alternate (p a) = 1 := (crossed_iff _).mp (hp alternate witness) a
  cases h : p a <;> rw [h] at one <;> contradiction

theorem no_gluing :
    ¬ ∃ p : V → V, ∀ w,
      (tight w first ↔ tight (w ∘ p) first) ∧
      (tight w second ↔ tight (w ∘ p) second) ∧
      (tight w straight ↔ tight (w ∘ p) crossed) := by
  rintro ⟨p, hp⟩
  exact no_transport ⟨p, fun w h =>
    ⟨(hp w).1.mp h.1, (hp w).2.1.mp h.2.1, (hp w).2.2.mp h.2.2⟩⟩

-- The stronger, original feasible region excludes the alternating example.
theorem omitted_bound : ¬ (∀ i j : V, i ≠ j → alternate i + alternate j ≤ 2) := by
  intro h
  exact (by decide : ¬ (alternate b + alternate c ≤ 2)) (h b c (by decide))

#print axioms every_pair
#print axioms straight_iff
#print axioms crossed_iff
#print axioms witness
#print axioms no_transport
#print axioms no_gluing
#print axioms omitted_bound
end OrbitCover
