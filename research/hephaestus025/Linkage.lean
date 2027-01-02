import Init

namespace Trust

-- The axes are quiet, cue only, probe only, and their combination.
abbrev Table := Bool → Bool → Bool → Bool → Int

def Triples (f : Table) : Nat → Bool → Bool → Bool → Int
  | 0, a,b,c => f false a b c + f true a b c
  | 1, a,b,c => f a false b c + f a true b c
  | 2, a,b,c => f a b false c + f a b true c
  | _, a,b,c => f a b c false + f a b c true

def turn (x : Int) (bit : Bool) : Int := if bit then -x else x

theorem step (f g : Bool → Int) (h : f false + f true = g false + g true)
    (b : Bool) : f b - g b = turn (f false - g false) b := by
  cases b <;> simp [turn] <;> omega

def origin (f : Table) := f false false false false
def joint (f : Table) := f false false false true

theorem alternate (f g : Table) (h : Triples f = Triples g) (a b c d : Bool) :
    f a b c d - g a b c d =
      turn (turn (turn (turn (origin f - origin g) a) b) c) d := by
  have eq (i : Nat) (x y z : Bool) : Triples f i x y z = Triples g i x y z := by rw [h]
  rw [step (f a b c) (g a b c) (eq 3 a b c) d]
  rw [step (fun j => f a b j false) (fun j => g a b j false) (eq 2 a b false) c]
  rw [step (fun j => f a j false false) (fun j => g a j false false) (eq 1 a false false) b]
  rw [step (fun j => f j false false false) (fun j => g j false false false)
    (eq 0 false false false) a]
  rfl

def odd (f : Table) :=
  f false false false true + f false false true false +
  f false true false false + f true false false false +
  f false true true true + f true false true true +
  f true true false true + f true true true false

theorem stride (f g : Table) (h : Triples f = Triples g) :
    odd f - odd g = 8 * (joint f - joint g) := by
  have h1 := alternate f g h false false false true
  have h2 := alternate f g h false false true false
  have h3 := alternate f g h false true false false
  have h4 := alternate f g h true false false false
  have h5 := alternate f g h false true true true
  have h6 := alternate f g h true false true true
  have h7 := alternate f g h true true false true
  have h8 := alternate f g h true true true false
  simp [turn, odd, joint] at *
  omega

theorem smallError (f g : Table) (h : Triples f = Triples g) (report : Int)
    (hf : (odd f - report).natAbs ≤ 3) (hg : (odd g - report).natAbs ≤ 3) :
    f = g := by
  have jump := stride f g h
  have first := alternate f g h false false false true
  simp [joint, turn] at jump first
  have anchor : origin f - origin g = 0 := by omega
  funext a b c d
  have v := alternate f g h a b c d
  simp [anchor, turn] at v
  omega

def stripe (which a b c d : Bool) : Int :=
  if (a ^^ b ^^ c ^^ d) = which then 1 else 0

theorem sameTriples : Triples (stripe false) = Triples (stripe true) := by
  funext i a b c
  match i with
  | 0 | 1 | 2 | _ + 3 => cases a <;> cases b <;> cases c <;> simp [Triples, stripe]

theorem oppositeVerdicts :
    joint (stripe false) = 0 ∧ joint (stripe true) = 1 ∧
    odd (stripe false) = 0 ∧ odd (stripe true) = 8 := by decide

theorem fourErrors :
    (odd (stripe false) - 4).natAbs = 4 ∧ (odd (stripe true) - 4).natAbs = 4 := by
  decide

#print axioms step
#print axioms alternate
#print axioms stride
#print axioms smallError
#print axioms sameTriples
#print axioms oppositeVerdicts
#print axioms fourErrors
end Trust
