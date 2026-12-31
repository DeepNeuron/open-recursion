import Std

/-!
A library has two arbitrary binary tables. For each of six tasks it may
choose either table and a polarity. Each entry of a signed assignment
is 0 (unused), 1 (direct) or -1 (inverted). A hit contributes +1 and a
miss -1. We bound the maximum signed surplus, including nonlinear tables.
-/
namespace Library

structure Assignment where
  a : Int
  b : Int
  c : Int
  d : Int
  e : Int
  f : Int

def choices : List Int := [-1,0,1]
def assignments : List Assignment :=
  choices.flatMap fun a => choices.flatMap fun b =>
  choices.flatMap fun c => choices.flatMap fun d =>
  choices.flatMap fun e => choices.map fun f => ⟨a,b,c,d,e,f⟩

def size (w : Assignment) :=
  w.a.natAbs + w.b.natAbs + w.c.natAbs + w.d.natAbs + w.e.natAbs + w.f.natAbs

def sign (b : Bool) : Int := if b then -1 else 1

-- The six columns are pairwise disagreements on wires 0..3.
def row (w : Assignment) (x : Nat) : Int :=
  let a := sign (x.testBit 0)
  let b := sign (x.testBit 1)
  let c := sign (x.testBit 2)
  let d := sign (x.testBit 3)
  w.a*a*b + w.b*a*c + w.c*b*c + w.d*a*d + w.e*b*d + w.f*c*d

def gain (q : Nat → Bool) (w : Assignment) (xs : List Nat) : Int :=
  (xs.map (fun x => sign (q x) * row w x)).sum

def envelope (w : Assignment) (xs : List Nat) : Int :=
  (xs.map (fun x => ((row w x).natAbs : Int))).sum

theorem majorize (q : Nat → Bool) (w : Assignment) (xs : List Nat) :
    gain q w xs ≤ envelope w xs := by
  induction xs with
  | nil => simp [gain, envelope]
  | cons x xs ih =>
    have h : sign (q x) * row w x ≤ ((row w x).natAbs : Int) := by
      cases e : q x <;> simp [sign] <;> omega
    simp only [gain, envelope, List.map_cons, List.sum_cons] at *
    omega

def cap : Nat → Int
  | 0 => 0
  | 1 | 2 => 16
  | 3 => 24
  | _ => 32

set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

-- 3^6 certificates suffice. The question's 16 output bits remain free.
theorem census : assignments.length = 729 ∧
    assignments.all (fun w => decide (envelope w (List.range 16) ≤ cap (size w))) = true := by
  decide +kernel

theorem ceiling (q r : Nat → Bool) (u v : Assignment)
    (hu : u ∈ assignments) (hv : v ∈ assignments) (h : size u + size v = 6) :
    gain q u (List.range 16) + gain r v (List.range 16) ≤ 48 := by
  have bound (w : Assignment) (hw : w ∈ assignments) :
      envelope w (List.range 16) ≤ cap (size w) :=
    of_decide_eq_true (List.all_eq_true.mp census.2 w hw)
  have a := Int.le_trans (majorize q u _) (bound u hu)
  have b := Int.le_trans (majorize r v _) (bound v hv)
  have c : cap (size u) + cap (size v) ≤ 48 := by
    have all : (List.range 7).all (fun k => decide (cap k + cap (6-k) ≤ 48)) = true := by decide
    rw [show size v = 6 - size u by omega]
    exact of_decide_eq_true (List.all_eq_true.mp all (size u) (List.mem_range.mpr (by omega)))
  omega

def qA : Nat → Bool := Nat.testBit 960
def qB : Nat → Bool := Nat.testBit 22122

-- Tasks 6,10,12 use A with task 6 inverted. The rest use B.
theorem attained :
    gain qA ⟨0,0,-1,0,1,1⟩ (List.range 16) +
    gain qB ⟨1,1,0,1,0,0⟩ (List.range 16) = 48 := by decide +kernel

-- Correct minus incorrect <= 48 out of 96.
theorem hits (yes no : Nat) (n : yes + no = 96) (surplus : (yes : Int) - no ≤ 48) :
    yes ≤ 72 := by omega

end Library

#print axioms Library.census
#print axioms Library.majorize
#print axioms Library.ceiling
#print axioms Library.attained
#print axioms Library.hits
