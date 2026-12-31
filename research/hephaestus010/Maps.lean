import Std

namespace Maps

-- Codes 0..255 represent subsets of the eight possible challenges.
def inputs := List.range 8
def chosen (mask : Nat) := inputs.filter (fun i => mask.testBit i)
def sides := (List.range 256).filter (fun s => (chosen s).length == 4)
def known := [15, 240]  -- bits 0..3 and 4..7

def hits (xs : List Nat) (s : Nat) := xs.filter (fun i => s.testBit i)
def misses (xs : List Nat) (s : Nat) := xs.filter (fun i => !(s.testBit i))
def response (s y x : Nat) := if s.testBit x then y else x

-- If at most one challenged input is overwritten, return that input
-- as the replacement. The identity transcript remains possible.
theorem collision (xs : List Nat) (s : Nat) (h : (hits xs s).length ≤ 1) :
    ∃ y, xs.map (response s y) = xs := by
  cases e : hits xs s with
  | nil =>
    refine ⟨0, List.map_congr_left ?_ |>.trans (List.map_id _)⟩
    intro x hx
    have hn : s.testBit x = false := by
      cases he : s.testBit x
      · rfl
      have hm : x ∈ hits xs s := List.mem_filter.mpr ⟨hx, he⟩
      simp [e] at hm
    simp [response, hn]
  | cons y ys =>
    rw [e] at h
    have hy : ys = [] := by simpa using h
    subst ys
    refine ⟨y, List.map_congr_left ?_ |>.trans (List.map_id _)⟩
    intro x hx
    by_cases b : s.testBit x = true
    · have hm : x ∈ hits xs s := List.mem_filter.mpr ⟨hx, b⟩
      simp [e] at hm
      simp [response, b, hm]
    · simp [response, b]

def two (xs : List Nat) : Bool :=
  match xs with
  | u :: v :: _ => u != v
  | _ => false

theorem varies (xs : List Nat) (h : two xs = true) (y : Nat) :
    ∃ x ∈ xs, x ≠ y := by
  match xs with
  | [] => simp [two] at h
  | [_] => simp [two] at h
  | u :: v :: rest =>
    by_cases e : u = y
    · subst u
      simp [two] at h
      exact ⟨v, by simp, Ne.symm h⟩
    · exact ⟨u, by simp, e⟩

def separates (xs : List Nat) (s : Nat) := two (hits xs s) && two (misses xs s)

-- One output differs from the input, and for each purported constant
-- some output differs from it. Covers every replacement symbol.
theorem distinguish (xs : List Nat) (s y : Nat) (h : separates xs s = true) :
    (∃ x ∈ xs, response s y x ≠ x) ∧ (∀ z, ∃ x ∈ xs, response s y x ≠ z) := by
  simp only [separates, Bool.and_eq_true] at h
  obtain ⟨x, hx, ne⟩ := varies _ h.1 y
  obtain ⟨mem, b⟩ := List.mem_filter.mp hx
  refine ⟨⟨x, mem, ?_⟩, ?_⟩
  · simpa [response, b] using Ne.symm ne
  · intro z
    obtain ⟨u, hu, nu⟩ := varies _ h.2 z
    obtain ⟨m, c⟩ := List.mem_filter.mp hu
    simp at c
    exact ⟨u, m, by simpa [response, c] using nu⟩

def blocked (menu : List Nat) (limit : Nat) :=
  (List.range 256).all fun mask =>
    let xs := chosen mask
    decide (limit ≤ xs.length) || menu.any (fun s => decide ((hits xs s).length ≤ 1))

set_option maxRecDepth 4096
set_option maxHeartbeats 8000000

theorem four : blocked known 4 = true ∧ known.all (separates [0,1,4,5]) = true := by
  decide +kernel

theorem six : sides.length = 70 ∧ blocked sides 6 = true ∧
    sides.all (separates [0,1,2,3,4,5]) = true := by decide +kernel

-- With one query per coin, the two lists of possible outputs differ
-- at most by a permutation, for any replacement y.
theorem single (bit : Bool) (x y : Nat) :
    List.Perm [if bit then y else x, if bit then x else y] [x,y] := by
  cases bit
  · exact List.Perm.refl _
  · exact List.Perm.swap _ _ _

end Maps

#print axioms Maps.single
#print axioms Maps.collision
#print axioms Maps.distinguish
#print axioms Maps.four
#print axioms Maps.six
