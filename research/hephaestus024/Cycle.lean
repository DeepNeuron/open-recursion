import Ranks

namespace Instrument

-- The first beam fixes a sign convention. A true bit means a negative sign.
structure Scene where
  b : Bool
  c : Bool
  d : Bool
  deriving DecidableEq

inductive Edge where
  | ab | bc | cd | ad
  deriving DecidableEq
open Edge

def ends (s : Scene) : Edge → Bool × Bool
  | ab => (false, s.b)
  | bc => (s.b, s.c)
  | cd => (s.c, s.d)
  | ad => (false, s.d)

def sign (x : Bool) : Int := if x then -1 else 1

-- A port is an edge and a choice of difference (true) or sum (false).
def level (s : Scene) (p : Edge × Bool) : Nat :=
  let (u,v) := ends s p.1
  (sign u + if p.2 then -sign v else sign v).natAbs

def changed (s : Scene) (e : Edge) := (ends s e).1 ^^ (ends s e).2

theorem bright (s : Scene) (e : Edge) :
    level s (e,changed s e) = 2 ∧ level s (e,!(changed s e)) = 0 := by
  simp only [level, changed]
  cases ends s e with
  | mk u v => cases u <;> cases v <;> decide

-- A loss on either port of a link leaves the other three links intact.
-- Only require the forced comparisons between surviving ports.
def Reports (s : Scene) (lost : Edge × Bool) (k : Edge × Bool → Nat) : Prop :=
  ∀ p q, p ≠ lost → q ≠ lost → level s p + 1 < level s q → k p < k q

theorem readLink (s : Scene) (lost : Edge × Bool) (k : Edge × Bool → Nat)
    (valid : Reports s lost k) (e : Edge) (live : e ≠ lost.1) :
    changed s e = decide (k (e,false) < k (e,true)) := by
  have ne (b : Bool) : (e,b) ≠ lost :=
    fun h => live (congrArg Prod.fst h)
  have facts := bright s e
  have lt := valid _ _ (ne (!(changed s e))) (ne (changed s e)) (by omega)
  cases h : changed s e <;> simp [h] at lt ⊢ <;> omega

theorem connected (s t : Scene) (broken : Edge)
    (same : ∀ e, e ≠ broken → changed s e = changed t e) : s = t := by
  have a := same ab
  have b := same bc
  have c := same cd
  have d := same ad
  clear same
  rcases s with ⟨u,v,w⟩
  rcases t with ⟨x,y,z⟩
  cases broken <;> revert u v w x y z <;> decide

theorem oneLoss (s t : Scene) (lost : Edge × Bool) (k : Edge × Bool → Nat)
    (u : Reports s lost k) (v : Reports t lost k) : s = t := by
  apply connected s t lost.1
  intro e live
  exact (readLink s lost k u e live).trans (readLink t lost k v e live).symm

#print axioms bright
#print axioms readLink
#print axioms connected
#print axioms oneLoss
end Instrument
