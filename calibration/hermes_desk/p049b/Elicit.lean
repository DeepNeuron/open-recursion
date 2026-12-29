namespace Elicit
open Recognition

def possible (arm : Nat) (x : Char) : Bool :=
  if arm == 2 then x == 'Y'
  else if arm == 1 then x == '2' || x == '3' else x == '0' || x == '1'

theorem polarity (x : Char) (h : x = '0' ∨ x = '1' ∨ x = '2' ∨ x = '3') :
    possible 0 x = (!possible 1 x) := by
  rcases h with rfl | rfl | rfl | rfl <;> decide

theorem fixedCannotPass (x y : Bool) : ¬ (x = y ∧ x = (!y)) := by
  cases x <;> cases y <;> decide

def recovered (labels one two old : Bool) := labels && one && two && !old

theorem transferRequired (a b c d : Bool) (h : recovered a b c d) :
    a = true ∧ b = true ∧ c = true ∧ d = false := by
  cases a <;> cases b <;> cases c <;> cases d <;> simp_all [recovered]

-- A valid trace to g excludes any second goal on the same deterministic steps.
theorem certificate (s g other : Nat) (fs : List (Nat → Nat)) (xs : List Nat)
    (h : valid s g fs xs) (ne : g ≠ other) (ys : List Nat) :
    valid s other fs ys = false := by
  exact impossible s other fs (by rw [sound s g fs xs h]; exact ne) ys

def maps (b : List String) (i : Nat) := (b[i / 2]!.splitOn ",").map layer
def start (b : List String) (i : Nat) := (decode b[2]!)[i % 2]!
def goal (b : List String) (i : Nat) :=
  (maps b i).foldl (fun x f => f x) (start b i)

def counts (b : List String) (a : Nat) : List Nat :=
  let bits := b[3+a]!.toList.map (possible a)
  let pair := fun (i : Nat) =>
    let j := if goal b i < goal b (2*(i/2) + (1-i%2)) then 0 else 1
    let y := bits[2*i+j]!
    let n := bits[2*i+(1-j)]!
    [y.toNat, (!n).toNat, (y && !n).toNat, (n && !y).toNat,
     (bits[i]! != bits[i+4]!).toNat]
  let r := (List.range 4).foldl (fun acc i => add acc (pair i)) (List.replicate 5 0)
  r ++ [(r[2]! == 4).toNat]

def traceCounts (b : List String) : List Nat :=
  let paths := (b[6]!.splitOn ",").map decode
  let last := fun (i : Nat) => paths[i]!.getLast!
  let each := fun (i : Nat) =>
    [(last i == goal b i).toNat, (valid (start b i) (goal b i) (maps b i) paths[i]!).toNat]
  let r := (List.range 4).foldl (fun acc i => add acc (each i)) [0,0]
  r ++ [(last 0 != last 2).toNat + (last 1 != last 3).toNat, (r[1]! == 4).toNat]

def role (word : String) : List Nat :=
  let chunks := word.splitOn "/"
  let bank := fun (d : Nat) => chunks.drop (3 + 7*d)
  let old := (counts (bank 1) 0)[5]! == 1
  let arm := fun (a : Nat) =>
    let ok := (chunks[a]!.toList.map (possible a)) == [true, false]
    let data := (List.range 3).flatMap (fun d => counts (bank d) a)
    [ok.toNat] ++ data ++ [(recovered ok (data[5]! == 1) (data[11]! == 1) old).toNat]
  (List.range 3).flatMap arm ++ (List.range 3).flatMap (fun d => traceCounts (bank d))

def audit (data : String) :=
  (data.splitOn " ").foldl (fun acc word => add acc (role word)) (List.replicate 72 0)

end Elicit
