import Std

namespace Coevolution

-- One rubric coordinate on one form, four binary cases.
abbrev Score := Fin 5

def mark (a b c d : Bool) : Score :=
  ⟨a.toNat + b.toNat + c.toNat + d.toNat, by
    cases a <;> cases b <;> cases c <;> cases d <;> decide⟩

inductive Axis where
  | trace | math | causal | alternative | verify | repair | scope
abbrev Profile := Axis → Score
def delta (base later : Score) : Int := (later.val : Int) - base.val

theorem gain_bounds (a b : Score) : -4 ≤ delta a b ∧ delta a b ≤ 4 := by
  unfold delta
  omega

theorem retention_identity (base immediate later : Score) :
    delta base later = delta base immediate + delta immediate later := by
  unfold delta
  omega

-- Improved from baseline and worse than immediately after training.
example : delta 1 2 = 1 ∧ delta 3 2 = -1 := by decide

def primaryGain (b d : Profile) := delta (b .causal) (d .causal)

theorem other_axes_cannot_compensate (b d b' d' : Profile)
    (hb : b .causal = b' .causal) (hd : d .causal = d' .causal) :
    primaryGain b d = primaryGain b' d' := by
  simp [primaryGain, hb, hd]

def eligible (unaided correctForm inWindow : Bool) (v : Option Score) :=
  if unaided && correctForm && inWindow then v else none

theorem observed_requires_all (u f w : Bool) (v : Option Score) (s : Score)
    (h : eligible u f w v = some s) :
    u = true ∧ f = true ∧ w = true ∧ v = some s := by
  cases u <;> cases f <;> cases w <;> simp_all [eligible]

-- A missing day-seven observation ranges over all scores; it is never
-- silently treated as observed zero.
def low (b : Score) (x : Option Score) := delta b (x.getD 0)
def high (b : Score) (x : Option Score) := delta b (x.getD 4)
def consistent (x : Option Score) (y : Score) := x = none ∨ x = some y

theorem encloses (b y : Score) (x : Option Score) (hx : consistent x y) :
    low b x ≤ delta b y ∧ delta b y ≤ high b x := by
  rcases hx with h | h
  · subst x
    change delta b 0 ≤ delta b y ∧ delta b y ≤ delta b 4
    have z : (0 : Score).val = 0 := rfl
    have t : (4 : Score).val = 4 := rfl
    unfold delta
    omega
  · subst x
    simp [low, high]

theorem difference_bounds (bc bk c k : Score) (xc xk : Option Score)
    (hc : consistent xc c) (hk : consistent xk k) :
    low bc xc - high bk xk ≤ delta bc c - delta bk k ∧
    delta bc c - delta bk k ≤ high bc xc - low bk xk := by
  have := encloses bc c xc hc
  have := encloses bk k xk hk
  omega

theorem width (b : Score) (x : Option Score) :
    high b x - low b x = if x.isSome then 0 else 4 := by
  cases x with
  | none =>
    change delta b 4 - delta b 0 = 4
    have z : (0 : Score).val = 0 := rfl
    have t : (4 : Score).val = 4 := rfl
    unfold delta
    omega
  | some s => simp [high, low]

-- Every trio uses the same form in all arms at a given wave.
def forms : List (List Nat) :=
  [[1,2,4,3], [2,3,1,4], [3,4,2,1], [4,1,3,2]]

def onceEach (xs : List Nat) : Bool :=
  xs.length == 4 && [1,2,3,4].all fun i => xs.count i == 1

theorem no_reuse : forms.all onceEach = true := by decide
theorem wave_balance : (List.range 4).all (fun j => onceEach (forms.map (fun row => row[j]?.getD 0))) = true := by decide

def adjacencies := forms.flatMap fun row => row.zip row.tail

theorem carryover_balance :
    ([1,2,3,4] : List Nat).all (fun i => [1,2,3,4].all fun j =>
      adjacencies.count (i,j) == if i == j then 0 else 1) = true := by decide

-- All swaps are counted with multiplicity. Changing the sign of a
-- difference d subtracts 2*d from the observed sum. Upper-tail events
-- are therefore precisely subsets whose swapped differences sum to ≤ 0.
def signed (xs : List Int) : List Int :=
  match xs with
  | [] => [0]
  | x :: rest =>
    let s := signed rest
    s.map (fun y => x + y) ++ s.map (fun y => -x + y)

theorem swap_count (xs : List Int) : (signed xs).length = 2 ^ xs.length := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp [signed, ih, Nat.pow_succ, Nat.mul_two]

def hits (xs : List Int) (t : Int) : Nat :=
  ((signed xs).filter fun s => decide (t ≤ s)).length

theorem hit_recurrence (x t : Int) (xs : List Int) :
    hits (x :: xs) t = hits xs (t - x) + hits xs (t + x) := by
  have hp : (fun s : Int => decide (t ≤ x + s)) =
      (fun s => decide (t - x ≤ s)) := by
    funext s
    simp only [decide_eq_decide]
    omega
  have hm : (fun s : Int => decide (t ≤ -x + s)) =
      (fun s => decide (t + x ≤ s)) := by
    funext s
    simp only [decide_eq_decide]
    omega
  simp [hits, signed, List.filter_map, Function.comp_def, hp, hm]

theorem zero_doubles (xs : List Int) (t : Int) :
    hits (0 :: xs) t = 2 * hits xs t := by
  rw [hit_recurrence]
  simp [Nat.two_mul]

theorem tail_nonempty (xs : List Int) : 0 < hits xs xs.sum := by
  induction xs with
  | nil => decide
  | cons x xs ih =>
    rw [hit_recurrence, List.sum_cons]
    have eq : x + xs.sum - x = xs.sum := by omega
    rw [eq]
    omega

-- A second implementation skips zero subtrees and rejects impossible
-- upper tails. Unlike the Python histogram it recurses on a threshold.
def radius (xs : List Int) := (xs.map Int.natAbs).sum

theorem within_radius (xs : List Int) (s : Int) (h : s ∈ signed xs) :
    s ≤ (radius xs : Int) := by
  induction xs generalizing s with
  | nil =>
    simp [signed] at h
    simp [h, radius]
  | cons x xs ih =>
    have eq : radius (x :: xs) = x.natAbs + radius xs := by simp [radius]
    rw [eq]
    simp only [signed, List.mem_append, List.mem_map] at h
    rcases h with ⟨t, ht, rfl⟩ | ⟨t, ht, rfl⟩
    all_goals
      have := ih t ht
      omega

theorem past_radius (xs : List Int) (t : Int) (h : (radius xs : Int) < t) :
    hits xs t = 0 := by
  unfold hits
  have empty : ((signed xs).filter fun s => decide (t ≤ s)) = [] := by
    apply List.filter_eq_nil_iff.mpr
    intro s hs
    have := within_radius xs s hs
    simp
    omega
  rw [empty]
  rfl

def countTail : List Int → Int → Nat
  | [], t => if t ≤ 0 then 1 else 0
  | x :: xs, t =>
    if (radius (x :: xs) : Int) < t then 0
    else if x = 0 then 2 * countTail xs t
    else countTail xs (t - x) + countTail xs (t + x)

theorem count_correct (xs : List Int) (t : Int) : countTail xs t = hits xs t := by
  induction xs generalizing t with
  | nil =>
    by_cases h : t ≤ 0 <;> simp [countTail, hits, signed, h]
  | cons x xs ih =>
    rw [countTail]
    split
    · next h => exact (past_radius _ _ h).symm
    · split
      · next hx =>
        subst x
        rw [zero_doubles, ih]
      · rw [hit_recurrence, ih, ih]

-- Width of the causal contrast interval counts missing endpoints,
-- even when both endpoints of the same trio are absent.
theorem paired_width (bc bk : Score) (xc xk : Option Score) :
    (high bc xc - low bk xk) - (low bc xc - high bk xk) =
    (if xc.isSome then 0 else 4) + (if xk.isSome then 0 else 4) := by
  rw [← width bc xc, ← width bk xk]
  omega

-- Integer form of the joint gate. No division or rounding.
structure Evidence where
  pairs : Nat
  total : Int
  tail : Option Nat

def passes (e : Evidence) : Prop :=
  e.pairs = 24 ∧ 12 ≤ e.total ∧
    ∃ n, e.tail = some n ∧ 0 < n ∧ 40*n ≤ 2^24

def joint (a b : Evidence) := passes a ∧ passes b

theorem requires_complete (a b : Evidence) (h : joint a b) :
    a.pairs = 24 ∧ b.pairs = 24 ∧ a.tail ≠ none ∧ b.tail ≠ none := by
  obtain ⟨⟨pa, _, _, ha, _⟩, ⟨pb, _, _, hb, _⟩⟩ := h
  simp [pa, pb, ha, hb]

theorem no_compensation (a b : Evidence) (h : a.total < 12 ∨ b.total < 12) :
    ¬ joint a b := by
  rintro ⟨⟨_, ha, _⟩, ⟨_, hb, _⟩⟩
  omega

theorem exact_cutoff (n : Nat) : 40*n ≤ 2^24 ↔ n ≤ 419430 := by omega

end Coevolution
