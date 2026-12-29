import Init

namespace Integrity

-- Evaluate the step at the claimed input, not at a silently repaired input.
def first (s : Nat) : List (Nat → Nat) → List Nat → Option Nat
  | [], [] => none
  | f :: fs, x :: xs =>
    if f s = x then (first x fs xs).map Nat.succ else some 0
  | _, _ => some 0

def follow (s : Nat) : List (Nat → Nat) → List Nat
  | [] => []
  | f :: fs => f s :: follow (f s) fs

theorem clean_iff (s : Nat) (fs : List (Nat → Nat)) (xs : List Nat) :
    first s fs xs = none ↔ xs = follow s fs := by
  induction fs generalizing s xs with
  | nil => cases xs <;> simp [first, follow]
  | cons f fs ih =>
    cases xs with
    | nil => simp [first, follow]
    | cons x xs =>
      by_cases h : f s = x
      · subst x
        simp [first, follow, ih]
      · simp [first, follow, h, Ne.symm h]

theorem laterCannotRepair (s i : Nat) (f : Nat → Nat) (fs : List (Nat → Nat))
    (xs : List Nat) (h : i ≠ f s) : first s (f :: fs) (i :: xs) = some 0 := by
  simp [first, Ne.symm h]

-- Non-injective second steps can hide a single error.
theorem mergeWitness (f g : Nat → Nat) (s x : Nat)
    (wrong : x ≠ f s) (same : g x = g (f s)) :
    g x = g (f s) ∧ first s [f,g] [x,g (f s)] = some 0 :=
  ⟨same, laterCannotRepair _ _ _ _ _ wrong⟩

-- For an injective second step, returning to the gold endpoint costs another error.
theorem cancellation (f g : Nat → Nat) (s x : Nat)
    (inj : ∀ a b, g a = g b → a = b) (wrong : x ≠ f s) :
    g x ≠ g (f s) := fun h => wrong (inj _ _ h)

def crossed (a b c d : Bool) := a && !b && !c && d

theorem ruleOnly (a b : Bool) : crossed a a b b = false := by
  cases a <;> cases b <;> decide

theorem traceOnly (a b : Bool) : crossed a b a b = false := by
  cases a <;> cases b <;> decide

def val (s : List Char) (i : Nat) := s[i]!.toNat - '0'.toNat
def gold (s : List Char) : Nat :=
  let fs := (List.range 4).map fun i => fun x => val s (4*i+x)
  let xs := (List.range 4).map fun i => val s (17+i)
  ((first (val s 16) fs xs).map Nat.succ).getD 0

def block (rows : List (List Char)) : List Nat :=
  let yes := fun i => val rows[i]! 21 == 1
  let ok := fun i => yes i == (gold rows[i]! == 0)
  let loc := fun i => val rows[i]! 22 == gold rows[i]!
  let full := (List.range 4).all ok
  [ (ok 0).toNat + (ok 3).toNat, (ok 1).toNat + (ok 2).toNat,
    (ok 0 && ok 1).toNat + (ok 2 && ok 3).toNat,
    (!ok 0 && !ok 1).toNat + (!ok 2 && !ok 3).toNat,
    (yes 0 != yes 2).toNat + (yes 1 != yes 3).toNat, full.toNat,
    (loc 0).toNat + (loc 3).toNat, (loc 1).toNat + (loc 2).toNat,
    (ok 1 && loc 1).toNat + (ok 2 && loc 2).toNat,
    (full && (List.range 4).all loc).toNat,
    (ok 4).toNat, (loc 4).toNat, (ok 4 && loc 4).toNat ]

def distinct (i j : Nat) : Bool :=
  i / 6 != j / 6 && i / 3 % 2 != j / 3 % 2 && i % 3 != j % 3

def role (word : String) : List Nat :=
  let chunks := word.splitOn "/"
  let a := chunks[0]!.take 2 == "YN"
  let b := chunks[0]!.drop 2 == "01234"
  let rows := chunks.tail.map String.toList
  let blocks := (List.range 12).map fun i => block ((rows.drop (5*i)).take 5)
  let good := (List.range 12).filter fun i => blocks[i]![9]! == 1
  let transfer := good.any fun i => good.any (distinct i)
  let codes := rows.map fun row => 5 * gold row + val row 22
  [a.toNat, b.toNat, (a && b).toNat, (blocks.any fun z => z[5]! == 1).toNat,
   (!good.isEmpty).toNat, transfer.toNat] ++ blocks.flatten ++
   (List.range 25).map (fun k => codes.count k)

def audit (data : String) :=
  (data.splitOn " ").foldl (fun acc word => List.zipWith (· + ·) acc (role word))
    (List.replicate 187 0)

end Integrity
