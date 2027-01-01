import Std

namespace Minds

/-- Bits in the order bearer, medium and language. True means decline. -/
structure Pattern where
  s : Bool
  b : Bool
  m : Bool
  bm : Bool
  l : Bool
  bl : Bool
  ml : Bool
  o : Bool

def lost (a b : Bool) : Bool := a && !b

def edges (p : Pattern) : Nat :=
  [lost p.s p.b, lost p.m p.bm, lost p.l p.bl, lost p.ml p.o,
   lost p.s p.m, lost p.b p.bm, lost p.l p.ml, lost p.bl p.o,
   lost p.s p.l, lost p.b p.bl, lost p.m p.ml, lost p.bm p.o].count true

def bearer (p : Pattern) : Bool :=
  lost p.s p.b || lost p.m p.bm || lost p.l p.bl || lost p.ml p.o

def medium (p : Pattern) : Bool :=
  lost p.s p.m || lost p.b p.bm || lost p.l p.ml || lost p.bl p.o

def language (p : Pattern) : Bool :=
  lost p.s p.l || lost p.b p.bl || lost p.m p.ml || lost p.bm p.o

/-- Pricing is per aligned gain/loss case. -/
def cost (shared : Bool) (p : Pattern) : Nat :=
  if shared then [bearer p, medium p, language p].count true else edges p

def rate (shared : Bool) := if shared then 1 else 3

theorem cube_lower (shared : Bool) (p : Pattern) (hs : p.s = true) (ho : p.o = false) :
    rate shared ≤ cost shared p := by
  rcases p with ⟨s,b,m,bm,l,bl,ml,o⟩
  change s = true at hs
  change o = false at ho
  subst s
  subst o
  revert shared b m bm l bl ml
  decide

/-- With shared exceptions cut the bearer face. Otherwise cut the three
incoming edges of the destination. -/
def split (shared x y : Bool) : Pattern :=
  let z := if shared then y else x
  ⟨x,z,x,z,x,z,x,y⟩

theorem cube_upper (shared x block : Bool) :
    cost shared (split shared x (x && !block)) =
      if x && block then rate shared else 0 := by
  revert shared x block
  decide

/-- No bearer implication means even perfect medium and language transfer
is compatible with protecting every self and ignoring every other. -/
theorem no_bearer :
    let p := split true true false
    p.s = true ∧ p.o = false ∧ medium p = false ∧ language p = false := by decide

/-- Equal opacity by itself places no restriction on a rule that can
also depend on personal continuity. -/
structure Subject where
  accessible : Bool
  continuous : Bool

def future : Subject := ⟨false,true⟩
def stranger : Subject := ⟨false,false⟩

theorem opacity_only (judge : Bool → Bool) :
    judge future.accessible = judge stranger.accessible := rfl

theorem rivals :
    ∃ f g : Subject → Bool, f future = true ∧ g future = true ∧
      f stranger = true ∧ g stranger = false :=
  ⟨fun _ => true, Subject.continuous, rfl, rfl, rfl, rfl⟩

#print axioms cube_lower
#print axioms cube_upper
#print axioms no_bearer
#print axioms opacity_only
#print axioms rivals
end Minds
