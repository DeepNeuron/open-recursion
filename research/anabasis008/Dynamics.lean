import Escape
namespace Escape

abbrev Stock := Nat × Nat
abbrev Sensor := Int × Int
inductive Cmd | a | b | c deriving DecidableEq
open Cmd

def encode (z : Stock) : Sensor :=
  let u : Int := 2*(z.1 : Int) + 3*(z.2 : Int)
  (u, u*u + z.1 + z.2)

def decode (p : Sensor) : Stock :=
  ((value X p.1 p.2).toNat, (value Y p.1 p.2).toNat)

theorem invert (z : Stock) : decode (encode z) = z := by
  rcases z with ⟨x,y⟩
  simp only [encode, decode, value, X, Y, Int.mul_zero, Int.mul_one, Int.mul_neg,
    Prod.mk.injEq]
  constructor <;> omega

-- Commands A and C target one coordinate each. B targets both.
def advance (z : Stock) : Cmd → Stock
  | a => (z.1-1,z.2)
  | b => (z.1-1,z.2-1)
  | c => (z.1,z.2-1)

def move (z : Stock) (i : Cmd) := decide (advance z i ≠ z)
def run (z : Stock) : List Cmd → List Bool
  | [] => []
  | i :: w => move z i :: run (advance z i) w

def fromReading (v : Sensor) (w : List Cmd) := run (decode v) w

theorem forecast (z : Stock) (w : List Cmd) :
    fromReading (encode z) w = run z w := by simp [fromReading, invert]

def after (z : Stock) (w : List Cmd) := w.foldl advance z

theorem useA (z : Stock) (n : Nat) : after z (List.replicate n a) = (z.1-n,z.2) := by
  induction n generalizing z with
  | zero => simp [after]
  | succ n ih =>
    rw [after, List.replicate_succ, List.foldl_cons]
    change after (advance z a) _ = _
    rw [ih]
    simp [advance]
    omega

theorem useC (z : Stock) (n : Nat) : after z (List.replicate n c) = (z.1,z.2-n) := by
  induction n generalizing z with
  | zero => simp [after]
  | succ n ih =>
    rw [after, List.replicate_succ, List.foldl_cons]
    change after (advance z c) _ = _
    rw [ih]
    simp [advance]
    omega

-- Exact observable state. Every distinct pair has a separating continuation.
theorem observable (z t : Stock)
    (h : ∀ w i, move (after z w) i = move (after t w) i) : z = t := by
  have testA (n : Nat) := h (List.replicate n a) a
  have testC (n : Nat) := h (List.replicate n c) c
  simp [useA, useC, move, advance] at testA testC
  have := testA z.1
  have := testA t.1
  have := testC z.2
  have := testC t.2
  apply Prod.ext <;> omega

-- No common order can make all next-command guards increasing.
theorem noScalar {S : Type} (le : S → S → Prop) (total : ∀ x y, le x y ∨ le y x)
    (score : Stock → S) (z : Stock) (hx : 0 < z.1) (hy : 0 < z.2) :
    ¬ ∀ u v i, le (score (after z u)) (score (after z v)) →
      move (after z u) i = true → move (after z v) i = true := by
  intro mono
  let l := List.replicate z.1 a
  let r := List.replicate z.2 c
  have ha := mono r l a
  have hc := mono l r c
  have order := total (score (after z l)) (score (after z r))
  simp [l, r, useA, useC, move, advance] at ha hc order
  rcases order with h | h
  · specialize hc h
    omega
  · specialize ha h
    omega

-- Two rival laws. One protects the last unit. One makes B atomic.
def reserve (z : Stock) (i : Cmd) : Stock :=
  let t := advance z i
  (if z.1 ≤ 1 then z.1 else t.1, if z.2 ≤ 1 then z.2 else t.2)

def atomic (z : Stock) (i : Cmd) : Stock :=
  if i = b ∧ (z.1 = 0 ∨ z.2 = 0) then z else advance z i

theorem safe (z : Stock) (i : Cmd) (x : 1 < z.1) (y : 1 < z.2) :
    reserve z i = advance z i ∧ atomic z i = advance z i ∧ move z i = true := by
  cases i <;> simp [reserve, atomic, advance, move, show ¬z.1 ≤ 1 by omega,
    show ¬z.2 ≤ 1 by omega, Nat.ne_of_gt (show z.1 > 0 by omega),
    Nat.ne_of_gt (show z.2 > 0 by omega)] <;> intro e <;> have hx := congrArg Prod.fst e <;> have hy := congrArg Prod.snd e <;> simp only at hx hy <;> omega

theorem fork :
    advance (1,0) b = (0,0) ∧ atomic (1,0) b = (1,0) ∧
    reserve (1,0) a = (1,0) ∧ advance (1,0) a = (0,0) := by decide

end Escape
