
namespace Published
open Transfer

-- Execute the exact input grid, including the agent-dependent pin order.
def bitText (s : List Bool) := String.mk (s.map fun v => if v then '1' else '0')

def manifest := (List.range 6).flatMap fun seat => grid.flatMap fun a =>
  banks.flatMap fun k => bits.map fun v =>
    let x := a.1
    let b := a.2.1
    let q := a.2.2
    let t := seat % 2 == 1
    let l := lift k b t
    let r := lift k b (!t)
    bitText ([x,b,q,v,l.1,l.2,r.1,r.2,code k q] ++ gold k v x b q)

-- Necessary conditions for the paired margins. They do not reconstruct
-- a joint response distribution or establish provenance.
structure Cell where
  cause : Nat
  cf : Nat
  test : Nat
  exact : Nat
  coherent : Nat
  twins : Nat
  reversed : Nat
  changed : Nat

def valid (c : Cell) :=
  let j := c.changed + c.cause
  c.cause ≤ 96 && c.cf ≤ 96 && c.test ≤ 96 &&
  c.exact ≤ min c.cause (min c.cf c.test) &&
  c.cause + c.cf + c.test ≤ 192 + c.exact &&
  c.exact ≤ c.coherent && c.coherent + c.cause ≤ 96 + c.exact &&
  c.changed ≤ 48 && 48 ≤ j && j % 2 == 0 &&
  c.cause ≤ 48 + c.changed &&
  2*c.twins + 48 ≤ j && 2*c.reversed + c.cause ≤ c.changed + 48 &&
  2*c.twins ≤ c.exact && c.exact ≤ 48 + c.twins &&
  2*c.reversed + c.exact ≤ c.coherent &&
  c.twins + c.reversed ≤ c.changed

structure Joint where
  consistent : Nat
  correct : Nat
  complete : Nat
  informativeCF : Nat
  informativeTest : Nat

def matching (j : Joint) (c : Cell) :=
  j.correct ≤ c.exact && j.complete ≤ c.twins &&
  c.exact + j.consistent ≤ 96 + j.correct

def pooled (j : Joint) (a b c : Cell) :=
  j.consistent ≤ 96 && j.correct ≤ j.consistent &&
  j.informativeCF ≤ 24 && j.informativeTest ≤ 24 &&
  j.complete == j.informativeCF + j.informativeTest &&
  2*j.complete ≤ j.correct && j.correct ≤ 48 + j.complete &&
  matching j a && matching j b && matching j c &&
  a.exact + b.exact + c.exact ≤ 192 + j.correct &&
  a.twins + b.twins + c.twins ≤ 96 + j.complete

def passes (j : Joint) := 12 < j.informativeCF && 12 < j.informativeTest

theorem global_floor (j : Joint) (h : passes j = true)
    (e : j.complete = j.informativeCF + j.informativeTest) : 26 ≤ j.complete := by
  simp [passes] at h
  omega

theorem pooled_gain_insufficient : passes ⟨54,54,27,12,15⟩ = false := by decide
-- Post hoc diagnostic. Parent predictions in a pair are ordered
-- direct then mediated, so the correct values are false then true.
def hits (a : Bool × Bool) := (!a.1).toNat + a.2.toNat
def change (a : Bool × Bool) := (a.1 != a.2).toNat
def aligned (a : Bool × Bool) := ((!a.1) && a.2).toNat

theorem one_pair (a : Bool × Bool) :
    hits a + change a = 1 + 2 * aligned a := by
  rcases a with ⟨x,y⟩
  cases x <;> cases y <;> decide

theorem identify (xs : List (Bool × Bool)) :
    (xs.map hits).sum + (xs.map change).sum =
    xs.length + 2 * (xs.map aligned).sum := by
  induction xs with
  | nil => rfl
  | cons a xs ih =>
    simp only [List.map_cons, List.sum_cons, List.length_cons]
    have := one_pair a
    omega

def rightBoth (c : Cell) := (c.cause + c.changed - 48) / 2
end Published
