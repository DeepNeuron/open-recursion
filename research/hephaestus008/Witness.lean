import Std
namespace Witness

-- Fix the program for which credit is being claimed.
abbrev Wire := Fin 3
abbrev Word := Wire → Bool
abbrev Known := Wire → Option Bool
inductive Event where
  | candidate
  | other
  | read (i : Wire) (b : Bool)

-- A stale candidate leaves everything intact. Other programs can
-- draw any word in the interior of the admissible family.
def possible : List Event → Word → Prop
  | [], _ => True
  | .candidate :: es, x => possible es x
  | .other :: es, _ => ∃ y, possible es y
  | .read i b :: es, x => x i = b ∧ possible es x

def fits (k : Known) (x : Word) := ∀ i b, k i = some b → x i = b

-- A different program invalidates all previous comparisons.
def consistent : List Event → Known → Prop
  | [], _ => True
  | .candidate :: es, k => consistent es k
  | .other :: es, _ => consistent es (fun _ => none)
  | .read i b :: es, k =>
    (∀ a, k i = some a → a = b) ∧
    consistent es (fun j => if j = i then some b else k j)

def extend (k : Known) : Word := fun i => (k i).getD false

theorem extendsKnown (k : Known) : fits k (extend k) := by
  intro i b h
  simp [extend, h]

theorem conflict (es : List Event) (k : Known) :
    consistent es k ↔ ∃ x, fits k x ∧ possible es x := by
  induction es generalizing k with
  | nil => exact ⟨fun _ => ⟨extend k, extendsKnown k, trivial⟩, fun _ => trivial⟩
  | cons e es ih =>
    cases e with
    | candidate => exact ih k
    | other =>
      simp only [consistent, possible, ih]
      constructor
      · rintro ⟨y,_,hy⟩
        exact ⟨extend k, extendsKnown k, y, hy⟩
      · rintro ⟨_,_,y,hy⟩
        exact ⟨y, by simp [fits], hy⟩
    | read i b =>
      simp only [consistent, possible, ih]
      constructor
      · rintro ⟨ok,x,hx,hp⟩
        have he : x i = b := hx i b (by simp)
        refine ⟨x, ?_, he, hp⟩
        intro j a ha
        by_cases eq : j = i
        · subst j
          exact he.trans (ok a ha).symm
        · exact hx j a (by simp [eq,ha])
      · rintro ⟨x,hx,he,hp⟩
        refine ⟨fun a ha => (hx i a ha).symm.trans he,x,?_,hp⟩
        intro j a ha
        by_cases eq : j = i
        · subst j
          simp at ha
          exact he.trans ha
        · exact hx j a (by simpa [eq] using ha)

-- With a fully known baseline, a contradiction is necessary and
-- sufficient to rule out the candidate being stale.
theorem credit (es : List Event) (x : Word) :
    ¬ consistent es (fun i => some (x i)) ↔ ¬ possible es x := by
  rw [conflict]
  apply not_congr
  constructor
  · rintro ⟨y,h,p⟩
    have : y = x := funext (fun i => h i _ rfl)
    exact this ▸ p
  · exact fun p => ⟨x, by simp [fits], p⟩

-- A changed value after a pool does not identify its author.
theorem pooled : ∀ x : Word, ∀ b : Bool,
    possible [.candidate, .other, .read 0 b] x ∧
    possible [.other, .candidate, .read 0 b] x := by
  intro x b
  exact ⟨⟨fun _ => b,rfl,trivial⟩,⟨fun _ => b,rfl,trivial⟩⟩

-- At most this charge for every early exit, and the all-zero path
-- actually spends the full 3271 units.
theorem budget :
    95*33 + 3*39 ≤ 3271 ∧ 96*33 + 2*39 ≤ 3271 ∧ 97*33 + 39 ≤ 3271 ∧
    97*33 + 31 + 39 ≤ 3271 ∧ 98*33 + 33 ≤ 3271 ∧
    98*33 + 11 + 13 ≤ 3271 ∧ 98*33 + 11 + 8 + 14 ≤ 3271 ∧
    98*33 + 11 + 8 + 9 + 9 = 3271 := by decide

-- Conditional miss numerators over 100^3 during rounds 98 and 99.
-- If idle works, the late Y branch of 98 may miss, but both X and Y
-- have a chance to expose idle in round 99.
def idleTail := 2*2*100 + 1*100*100 + 97*(97*100+3*2)
def restTail := 3*2*100 + 97*(98*100+2*2)

-- Common denominator 100^100. Bound misses in rounds 1..95 by
-- (2/100)^3 without needing to sum the geometric series.
def risk (tail : Nat) :=
  2^3 * 100^97 + 97^95 * 3 * 2^2 * 100^2 +
  97^96 * 3 * 2 * 100^2 + 97^97 * tail

theorem confidence :
    20 * risk idleTail < 100^100 ∧ 20 * risk restTail < 100^100 ∧
    20 * 2 < 100 := by decide +kernel

#print axioms conflict
#print axioms credit
#print axioms pooled
#print axioms budget
#print axioms confidence
end Witness
