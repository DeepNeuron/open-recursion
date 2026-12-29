namespace Published
open Memory

-- Nine cells in the full factorial. A policy seeing only the first
-- direction must give the same second answer for each of its three values.
theorem at_most_one (a : Char) :
    (a == 'D').toNat + (a == 'S').toNat + (a == 'E').toNat ≤ 1 := by
  by_cases h : a = 'D'
  · subst a; decide
  by_cases h' : a = 'S'
  · subst a; decide
  by_cases h'' : a = 'E'
  · subst a; decide
  simp [show (a == 'D') = false by simp [h], show (a == 'S') = false by simp [h'], show (a == 'E') = false by simp [h'']]

-- Each known direction occurs three times. Even if it is always
-- predicted correctly, one guess for the other direction hits at most
-- one of those three targets. The bound applies in either orientation.
def hits (x : Char) :=
  (x == 'D').toNat + (x == 'S').toNat + (x == 'E').toNat

theorem one_direction (guess : Char → Char) :
    hits (guess 'D') + hits (guess 'S') + hits (guess 'E') ≤ 3 := by
  unfold hits
  have h₁ := at_most_one (guess 'D')
  have h₂ := at_most_one (guess 'S')
  have h₃ := at_most_one (guess 'E')
  omega

-- In the complete Cartesian product a constant legal pair earns
-- exactly one point, even if the guess varies between blocks.
theorem constant_pair (x y : Char)
    (hx : x ∈ ['D', 'S', 'E']) (hy : y ∈ ['D', 'S', 'E']) :
    hits x * hits y = 1 := by
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hx hy
  rcases hx with rfl | rfl | rfl <;> rcases hy with rfl | rfl | rfl <;> decide

-- Of two presentations, exactly one right implies the answer changed.
theorem singleton_needs_flip (lo hi g : List Char)
    (h : (lo == g).toNat + (hi == g).toNat = 1) : lo ≠ hi := by
  intro eq
  subst hi
  cases e : lo == g <;> simp [e] at h

def directions := ['D', 'S', 'E']
def fullGrid (block : List String) :=
  block.length == 9 && directions.all fun a => directions.all fun b =>
    block.countP (fun s => target s.toList == [a,b]) == 1

def panelOK (rows : List (List String)) :=
  rows.length == 12 && (List.range 12).all fun n =>
    let block := rows[n]?.getD []
    fullGrid block && block.all fun s =>
      s.length == 4 && bit s.toList 0 == n % 2 &&
      [1,2,3].all fun k =>
        let v := bit s.toList k
        0 < v && v < 9 && decide (v < 10)

structure Cell where
  learning : Nat
  retention : Nat
  exact : Nat
  both : Nat
  flips : Nat
  gained : Nat
  lost : Nat

def possible (c reset : Cell) : Bool :=
  c.learning ≤ 108 && c.retention ≤ 108 &&
  c.exact ≤ min c.learning c.retention &&
  c.learning + c.retention ≤ 108 + c.exact &&
  2*c.both ≤ c.exact && c.exact ≤ 2*c.both + c.flips &&
  c.both + c.flips ≤ 54 &&
  c.gained ≤ c.both && c.lost ≤ reset.both &&
  c.gained + reset.both ≤ 54 &&
  c.both + c.lost == reset.both + c.gained

structure Arm where
  code : Cell
  routes : Cell

def total (a : Arm) := a.code.both + a.routes.both
def validArm (a reset : Arm) :=
  possible a.code reset.code && possible a.routes reset.routes

def comparison (a b : Arm) (win loss changed : Nat) : Bool :=
  total a + loss == total b + win &&
  win ≤ total a && loss ≤ total b && win + total b ≤ 108 &&
  win + loss ≤ changed && changed ≤ 108

def passes (coached reset solo neutral : Arm) : Bool :=
  total coached > total reset && total coached > total solo &&
  total coached > total neutral && coached.code.both > reset.code.both &&
  coached.routes.both > reset.routes.both

theorem no_pooling_rescue (c r s n : Arm)
    (h : c.code.both ≤ r.code.both ∨ c.routes.both ≤ r.routes.both) :
    passes c r s n = false := by
  simp only [passes, Bool.and_eq_false_iff, decide_eq_false_iff_not]
  omega
end Published
