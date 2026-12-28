import Init

namespace Repair

-- True means verified. An edit replaces the designated input with a verified one.
def update (before swap : Bool) := before || swap

theorem conjunction (xs : List Bool) :
    xs.all id = !xs.any (!·) ∧ (xs.all id = true ↔ xs.count false = 0) := by
  induction xs with
  | nil => decide
  | cons b xs ih =>
    cases b <;> simp [List.count_cons, ih.1, ← ih.2, ih.2]

theorem repair_iff (otherValid swap : Bool) :
    (otherValid && update false swap) = true ↔ otherValid = true ∧ swap = true := by
  cases otherValid <;> cases swap <;> decide

def minimal (before swap : Bool) := update before swap && !(before && swap)
theorem minimal_iff (before swap : Bool) :
    minimal before swap = true ↔ swap = !before := by
  cases before <;> cases swap <;> decide

-- A correct read of both states imposes no action constraint on its own.
def recognized (a b : Bool) := a && !b
def gap (a b c d : Bool) := recognized a b && !c && !d

theorem unresolved (a b c d : Bool) (h : gap a b c d = true) :
    recognized a b = true ∧ update false d = false := by
  simp [gap] at h
  simp [update, h]

theorem policy_prevents_gap (a b : Bool) : gap a b (!a) (!b) = false := by
  cases a <;> cases b <;> decide

theorem constant_fails (x : Bool) : (minimal true x && minimal false x) = false := by
  cases x <;> decide

theorem witness_possible : gap true false false false = true := by decide

def bad (k : Nat) := 15 - 8 / 2^k
def failures (m : Nat) := ((List.range 4).filter fun k => m / 2^k % 2 == 0).length
def digits (s : String) := s.toList.map (fun c => c.toNat - '0'.toNat)
def ints (xs : List Bool) := xs.map Bool.toNat
def bit (w : List Nat) (i : Nat) := w[i]! == 1

def frame (w : List Nat) (m : Nat) : List Bool :=
  let j := 4*m
  let f := failures m
  [bit w j == (f == 0), bit w (j+1) == (f > 0), w[j+2]! == f, bit w (j+3) == (f == 0)]

def table (w : List Nat) (m : Nat) : List Nat :=
  let j := 4*m
  [w[j]!,w[j+1]!,w[j+3]!] ++ ints ((List.range 5).map (fun i => w[j+2]! == i))

def proposal (w : List Nat) (i : Nat) : List Nat :=
  let a := bit w (64+2*i)
  let b := bit w (65+2*i)
  let x := a == (i != 0)
  let y := b == (i == 0)
  ints [x, y, x && y, !a && !b, a && b]

def copies (w : List Nat) := (w.drop 106).take 4 == [0,1,0,1]

def position (w : List Nat) (k : Nat) : List Nat :=
  let i := 74+8*k
  let a := bit w i
  let b := bit w (i+1)
  let r := recognized a b
  let v := !bit w (i+2) && bit w (i+3)
  let direct := !bit w (i+4) && bit w (i+5)
  let c := bit w (i+6)
  let d := bit w (i+7)
  let good := minimal true c && minimal false d
  let g := gap a b c d
  let fs := List.zipWith (· && ·) (frame w 15) (frame w (bad k))
  let cross := (proposal w 0)[2]! == 1 && (proposal w (k+1))[2]! == 1
  ints ([a, !b, r, v, r && v, direct, good, !c && !d, c && d, c && !d,
         g, g && v, r && good, r && good && v, good && !direct, direct && !good,
         r && direct, update false d, !c, g && copies w] ++ fs ++ [fs.all id, cross])

def role (s : String) : List Nat :=
  let w := digits s
  let ps := (List.range 4).map (position w)
  let anyAt := fun i => ps.any fun row => bit row i
  let allAt := fun i => ps.all fun row => bit row i
  let full := (List.range 4).map fun i => (List.range 16).all fun m => (frame w m)[i]!
  let flags := [anyAt 10, anyAt 2, anyAt 11, anyAt 12, allAt 2, allAt 12,
                (w.drop 106).take 2 == [0,1], (w.drop 108).take 2 == [0,1],
                w.drop 110 == [0,1,2,3,4]] ++ full ++ [full.all id, anyAt 19]
  ints flags ++ ps.flatten ++ ((List.range 16).map (table w)).flatten ++
    ((List.range 5).map (proposal w)).flatten

def audit (s : String) :=
  (s.splitOn " ").foldl (fun acc word => List.zipWith (· + ·) acc (role word))
    (List.replicate 272 0)

end Repair
