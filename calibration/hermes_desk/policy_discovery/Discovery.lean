import Std

namespace Discovery

-- A probe of one menu marks a subset of the possible omissions.
-- The assignment is known, so the retained count reveals one bit.
theorem count_bit (assigned omitted : Nat) (h : omitted ≤ assigned) :
    assigned - (assigned - omitted) = omitted := by omega

abbrev Policy := Nat → Nat
abbrev Box := Nat → List Nat
def Fits (B : Box) (x : Policy) := ∀ i, x i ∈ B i

inductive Tree where
  | stop (label : Nat)
  | ask (i : Nat) (marked : Nat → Bool) (yes no : Tree)

def run : Tree → Policy → Nat
  | .stop v, _ => v
  | .ask i f l r, x => if f (x i) then run l x else run r x

def depth : Tree → Nat
  | .stop _ => 0
  | .ask _ _ l r => max (depth l) (depth r) + 1

def leaves : Tree → List Nat
  | .stop v => [v]
  | .ask _ _ l r => leaves l ++ leaves r

theorem capacity (t : Tree) : (leaves t).length ≤ 2 ^ depth t := by
  induction t with
  | stop => simp [leaves,depth]
  | ask i f l r hl hr =>
    have a := Nat.pow_le_pow_right (by decide : 0 < 2) (Nat.le_max_left (depth l) (depth r))
    have b := Nat.pow_le_pow_right (by decide : 0 < 2) (Nat.le_max_right (depth l) (depth r))
    simp only [leaves, List.length_append, depth, Nat.pow_succ]
    omega

theorem ranking_bound (t : Tree) (h : 24 ≤ (leaves t).length) : 5 ≤ depth t := by
  apply Nat.le_of_not_lt
  intro h'
  have a := Nat.pow_le_pow_right (by decide : 0 < 2) (show depth t ≤ 4 by omega)
  have := capacity t
  omega

-- A star is one positive table and an opposite answer obtainable by
-- changing only i, for each i in a list. Any separator must visit each i.
def Star (t : Tree) (x : Policy) (is : List Nat) :=
  ∀ i ∈ is, ∃ y : Policy, (∀ j, j ≠ i → x j = y j) ∧ run t x ≠ run t y

theorem star_bound (t : Tree) (x : Policy) (menus : List Nat) (nd : menus.Nodup) (h : Star t x menus) :
    menus.length ≤ depth t := by
  suffices ∀ js : List Nat, js.Nodup → Star t x js → js.length ≤ depth t by
    exact this _ nd h
  clear h nd menus
  induction t with
  | stop v =>
    intro js _ hs
    cases js with
    | nil => simp
    | cons i rest =>
      obtain ⟨_,_,ne⟩ := hs i (by simp)
      exact False.elim (ne rfl)
  | ask k f l r hl hr =>
    intro js nd hs
    have len : js.length ≤ (js.erase k).length + 1 := by
      by_cases hk : k ∈ js
      · rw [List.length_erase_of_mem hk]; omega
      · simp [List.erase_of_not_mem hk]
    have sub : Star (if f (x k) then l else r) x (js.erase k) := by
      intro i hi
      have ne : k ≠ i := by
        intro eq
        subst i
        exact (List.Nodup.not_mem_erase nd) hi
      obtain ⟨y, eq, diff⟩ := hs i (List.mem_of_mem_erase hi)
      refine ⟨y, eq, ?_⟩
      simp only [run, ← eq k ne] at diff
      split <;> rename_i hv <;> simpa [hv] using diff
    simp only [depth]
    split at sub
    · have := hl _ (nd.erase k) sub; omega
    · have := hr _ (nd.erase k) sub; omega

-- Even after the first bit there is a ten-menu star in one branch.
-- The finite premise is checked below and independently enumerated in Python.
theorem certification_bound (k : Nat) (f : Nat → Bool) (l r : Tree)
    (x : Policy) (is : List Nat) (nd : is.Nodup) (n : is.length = 10)
    (h : ∀ i ∈ is, ∃ y : Policy, (∀ j, j ≠ i → x j = y j) ∧
      f (x k) = f (y k) ∧ run (.ask k f l r) x ≠ run (.ask k f l r) y) :
    11 ≤ depth (.ask k f l r) := by
  have s : Star (if f (x k) then l else r) x is := by
    intro i hi
    obtain ⟨y,eq,same,diff⟩ := h i hi
    refine ⟨y,eq,?_⟩
    simp only [run, ← same] at diff
    split <;> rename_i hv <;> simpa [hv] using diff
  have := star_bound _ _ _ nd s
  simp only [depth]
  split at this <;> omega

-- Arbitrary recovery. Each probe cuts one coordinate of the product.
def cost (n : Nat) : Nat := if n ≤ 1 then 0 else if n = 2 then 1 else 2
def budget (B : Box) (is : List Nat) := (is.map fun i => cost (B i).length).sum
def cut (B : Box) (k : Nat) (f : Nat → Bool) : Box :=
  fun i => if i = k then (B i).filter f else B i

theorem partition_size (xs : List Nat) (f : Nat → Bool) :
    (xs.filter f).length + (xs.filter fun a => !f a).length = xs.length := by
  induction xs with
  | nil => rfl
  | cons a xs ih => cases h : f a <;> simp [h] <;> omega

theorem budget_step (B : Box) (k : Nat) (f : Nat → Bool)
    (big : (B k).length ≤ 2 * ((B k).filter f).length)
    (is : List Nat) (nd : is.Nodup) :
    budget B is ≤ budget (cut B k f) is + 1 := by
  induction is with
  | nil => simp [budget]
  | cons i is ih =>
    obtain ⟨absent,tail⟩ := List.nodup_cons.mp nd
    simp only [budget,List.map_cons,List.sum_cons] at *
    by_cases he : i = k
    · subst i
      have eq : (is.map fun j => cost ((cut B k f) j).length) =
          is.map fun j => cost (B j).length := by
        apply List.map_congr_left
        intro j hj
        have ne : j ≠ k := by intro h; subst j; contradiction
        simp [cut, ne]
      rw [eq]
      simp only [cut, if_true, cost]
      repeat
        first | omega | split
    · have := ih tail
      simp only [cut, if_neg he] at *
      omega

def Exact (t : Tree) (B : Box) :=
  ∀ x y, Fits B x → Fits B y → run t x = run t y → x = y

theorem depth_bound (t : Tree) (B : Box) (is : List Nat) (nd : is.Nodup)
    (valid : ∀ i, (B i).Nodup ∧ 0 < (B i).length) (ex : Exact t B) :
    budget B is ≤ depth t := by
  induction t generalizing B with
  | stop v =>
    have small (i : Nat) : (B i).length ≤ 1 := by
      have nodup := (valid i).1
      have base (j : Nat) : ∃ a, a ∈ B j := by
        have len := (valid j).2
        cases h : B j with
        | nil => simp [h] at len
        | cons a xs => exact ⟨a, by simp⟩
      let x := fun j => Classical.choose (base j)
      have hx : Fits B x := fun j => Classical.choose_spec (base j)
      have only (a : Nat) (ha : a ∈ B i) : x i = a := by
        let y : Policy := fun j => if j = i then a else x j
        have hy : Fits B y := by
          intro j
          by_cases e : j = i
          · subst j; simpa [y] using ha
          · simpa [y,e] using hx j
        exact (congrFun (ex x y hx hy rfl) i).trans (by simp [y])
      match h : B i with
      | [] | [_] => simp
      | a :: b :: rest =>
        have e := (only a (by simp [h])).symm.trans (only b (by simp [h]))
        simp [h,e] at nodup
    clear nd
    induction is with
    | nil => simp [budget]
    | cons j js ih => simpa [budget,cost,small j] using ih
  | ask k f l r hl hr =>
    have step (g : Nat → Bool) (s : Tree)
        (big : (B k).length ≤ 2 * ((B k).filter g).length)
        (same : ∀ x, g (x k) = true → run (.ask k f l r) x = run s x)
        (ih : ∀ C, (∀ i, (C i).Nodup ∧ 0 < (C i).length) → Exact s C →
          budget C is ≤ depth s) : budget B is ≤ depth s + 1 := by
      have ok (i : Nat) : ((cut B k g) i).Nodup ∧ 0 < ((cut B k g) i).length := by
        by_cases e : i = k
        · subst i
          simp only [cut, if_true]
          have := (valid k).2
          exact ⟨(valid k).1.sublist (List.filter_sublist), by omega⟩
        · simpa [cut,e] using valid i
      have fits (x : Policy) (h : Fits (cut B k g) x) : Fits B x ∧ g (x k) = true := by
        constructor
        · intro i
          have := h i
          by_cases e : i = k <;> simp [cut,e] at this ⊢
          · exact this.1
          · exact this
        · have := h k; simp [cut] at this; exact this.2
      have exactChild : Exact s (cut B k g) := by
        intro x y hx hy eq
        obtain ⟨a,b⟩ := fits x hx
        obtain ⟨c,d⟩ := fits y hy
        exact ex x y a c (by rw [same x b, same y d, eq])
      have := ih _ ok exactChild
      have := budget_step B k g big is nd
      omega
    have p := partition_size (B k) f
    simp only [depth]
    by_cases big : (B k).length ≤ 2 * ((B k).filter f).length
    · have := step f l big (by intro x e; simp [run,e]) hl; omega
    · have := step (fun a => !f a) r (by omega) (by intro x e; simp at e; simp [run,e]) hr
      omega

def start : Box := fun i => List.range (if i < 6 then 2 else if i < 10 then 3
  else if i = 10 then 4 else 1)

theorem arbitrary_bound (t : Tree) (h : Exact t start) : 16 ≤ depth t := by
  have v (i : Nat) : (start i).Nodup ∧ 0 < (start i).length := by
    exact ⟨List.nodup_range, by simp [start]; repeat first | omega | split⟩
  have b : budget start (List.range 11) = 16 := by decide
  rw [← b]
  exact depth_bound t start _ List.nodup_range v h

-- Instantiate the ten-coordinate argument inside Lean as well. A choice
-- is encoded by its position within its menu, in the same order as start.
def menus : List (List Nat) :=
  [[0,1],[0,2],[0,3],[1,2],[1,3],[2,3],
   [0,1,2],[0,1,3],[0,2,3],[1,2,3],[0,1,2,3]]

def orders : Nat → List Nat → List (List Nat)
  | 0, _ => [[]]
  | n+1, xs => xs.flatMap fun x => (orders n (xs.erase x)).map (x :: ·)

def ranked := (orders 4 [0,1,2,3]).map fun p =>
  menus.map fun m => m.idxOf ((p.find? fun a => m.contains a).getD 4)

def asPolicy (xs : List Nat) : Policy := fun i => xs.getD i 0
def positions := List.range 11
def legal (xs : List Nat) : Bool :=
  xs.length == 11 && positions.all fun i => (start i).contains (asPolicy xs i)

def Certifies (t : Tree) := ∀ xs, legal xs = true →
  run t (asPolicy xs) = (if xs ∈ ranked then 1 else 0)

-- For first menu k (11 denotes an uninformative out-of-range query),
-- preserve its reply by avoiding k or by using two colliding positions.
def survives (k a b : Nat) (xs : List Nat) (i : Nat) : Bool :=
  (start i).any fun v =>
    let ys := xs.set i v
    !ranked.contains ys && legal ys &&
      (i != k || (asPolicy xs k == a && asPolicy ys k == b))

def ten (k a b : Nat) : Bool :=
  ranked.any fun xs => legal xs && positions.any fun j =>
    (positions.erase j).all (survives k a b xs)

def collisions : List (Nat × Nat) := [(0,1),(0,2),(1,2)]

-- For a pair, removing that coordinate from the required ten suffices.
-- On a larger menu, any binary marker must merge two of the first three IDs.
def covered : Bool :=
  (List.range 12).all fun k =>
    if k < 6 || k == 11 then ten k 0 0
    else collisions.all fun ab => ten k ab.1 ab.2

set_option maxHeartbeats 4000000 in
set_option maxRecDepth 8192 in
theorem coverage : covered = true ∧ ranked.length = 24 ∧ ranked.Nodup := by
  decide +kernel

theorem find_collision (f : Nat → Bool) :
    ∃ ab ∈ collisions, f ab.1 = f ab.2 := by
  cases h0 : f 0 <;> cases h1 : f 1 <;> cases h2 : f 2 <;>
    simp [collisions, h0, h1, h2]

theorem certification_exact_lower (k : Nat) (f : Nat → Bool) (l r : Tree)
    (correct : Certifies (.ask k f l r)) : 11 ≤ depth (.ask k f l r) := by
  let key := min k 11
  have all := List.all_eq_true.mp (show (List.range 12).all _ = true from coverage.1)
  have entry := all key (List.mem_range.mpr (by unfold key; omega))
  have witness : ∃ a b, f a = f b ∧ ten key a b = true := by
    split at entry
    · exact ⟨0,0,rfl,entry⟩
    · obtain ⟨ab,ha,hb⟩ := find_collision f
      exact ⟨ab.1,ab.2,hb,List.all_eq_true.mp entry ab ha⟩
  obtain ⟨a,b,hf,ok⟩ := witness
  obtain ⟨xs,mem,hxs⟩ := List.any_eq_true.mp ok
  obtain ⟨valid,rest⟩ := Bool.and_eq_true_iff.mp hxs
  obtain ⟨j,hj,s⟩ := List.any_eq_true.mp rest
  apply certification_bound k f l r (asPolicy xs) (positions.erase j)
    (List.nodup_range.erase j) (by rw [List.length_erase_of_mem hj]; decide)
  intro i hi
  obtain ⟨v,_,good⟩ := List.any_eq_true.mp (List.all_eq_true.mp s i hi)
  simp only [Bool.and_eq_true, Bool.not_eq_true',
    Bool.or_eq_true, bne_iff_ne, beq_iff_eq] at good
  obtain ⟨⟨out,legalAlt⟩,same⟩ := good
  have fixed (z : Nat) (ne : z ≠ i) : asPolicy xs z = asPolicy (xs.set i v) z := by
    simp [asPolicy,List.getD_eq_getElem?_getD,List.getElem?_set_ne (Ne.symm ne)]
  refine ⟨asPolicy (xs.set i v),fixed,?_,?_⟩
  · by_cases h : k = i
    · have ilt := List.mem_range.mp (List.mem_of_mem_erase hi)
      have keq : key = k := by unfold key; omega
      rw [keq] at same
      have e := same.resolve_left (by omega)
      rw [e.1, e.2, hf]
    · rw [fixed k h]
  · have no : xs.set i v ∉ ranked := by
      intro h
      have eq := List.contains_iff_mem.mpr h
      rw [out] at eq
      contradiction
    rw [correct xs valid, correct _ legalAlt, if_pos mem, if_neg no]
    decide

theorem certification_minimum (t : Tree) (hc : Certifies t) : 11 ≤ depth t := by
  cases t with
  | ask k f l r => exact certification_exact_lower k f l r hc
  | stop v =>
    let x : List Nat := [0,0,0,0,0,0,0,0,0,0,0]
    let y : List Nat := [0,0,0,0,0,0,0,0,0,0,1]
    have hx := hc x (by decide)
    have hy := hc y (by decide)
    rw [if_pos (show x ∈ ranked by decide)] at hx
    rw [if_neg (show y ∉ ranked by decide)] at hy
    simp [run] at hx hy
    omega

theorem reached (t : Tree) (x : Policy) : run t x ∈ leaves t := by
  induction t with
  | stop => simp [run,leaves]
  | ask i f l r a b => simp only [run,leaves,List.mem_append]; split <;> simp_all

theorem size_of_subset (xs ys : List Nat) (nd : xs.Nodup)
    (sub : ∀ x ∈ xs, x ∈ ys) : xs.length ≤ ys.length := by
  induction xs generalizing ys with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨ne,tail⟩ := List.nodup_cons.mp nd
    have mem := sub x (by simp)
    have h := ih (ys.erase x) tail (by
      intro y hy
      have yn : y ≠ x := by intro e; subst y; contradiction
      exact (List.mem_erase_of_ne yn).mpr (sub y (by simp [hy])))
    have pos : 0 < ys.length := List.length_pos_of_mem mem
    rw [List.length_erase_of_mem mem] at h
    simp only [List.length_cons]
    omega

theorem promised_minimum (t : Tree)
    (h : (ranked.map fun xs => run t (asPolicy xs)).Nodup) : 5 ≤ depth t := by
  apply ranking_bound
  have hs := size_of_subset _ (leaves t) h (by
    intro v hv
    obtain ⟨xs,_,eq⟩ := List.mem_map.mp hv
    rw [← eq]
    exact reached _ _)
  simpa [coverage.2.1] using hs

-- A transcript restricts only the menus it visits. A hypothetical
-- replacement in one cell is admissible exactly when all its marker
-- bits match the observations at that menu.
structure Observation where
  menu : Nat
  marker : Nat → Bool
  bit : Bool

def explains (log : List Observation) (x : Policy) :=
  ∀ q ∈ log, q.marker (x q.menu) = q.bit

def possible (log : List Observation) (i a : Nat) :=
  a ∈ start i ∧ ∀ q ∈ log, q.menu = i → q.marker a = q.bit

theorem exact_projection (log : List Observation) (x : Policy)
    (valid : Fits start x) (matchesLog : explains log x) (i a : Nat) :
    possible log i a ↔ ∃ y, Fits start y ∧ explains log y ∧ y i = a := by
  constructor
  · rintro ⟨legalA,ok⟩
    refine ⟨fun j => if j = i then a else x j, ?_, ?_, by simp⟩
    · intro j
      by_cases e : j = i
      · simpa [e] using legalA
      · simpa [e] using valid j
    · intro q hq
      by_cases e : q.menu = i
      · simpa [e] using ok q hq e
      · simpa [e] using matchesLog q hq
  · rintro ⟨y,vy,hy,rfl⟩
    exact ⟨vy i, fun q hq e => by simpa [e] using hy q hq⟩

-- Exploratory variant. Any fixed retained subset of a four-item menu.
-- Query AB, BC and ACD. Here a,b,c,d are retention indicators.
theorem subset_decode (a b c d : Nat) (hd : d ≤ 1) :
    ((a+b) + (b+c) + (a+c+d)) / 2 = a+b+c ∧
    ((a+b) + (b+c) + (a+c+d)) % 2 = d ∧
    (a+b+c) - (b+c) = a ∧ (a+b+c) - (a+b) = c ∧
    (a+b) + (b+c) - (a+b+c) = b := by omega

#print axioms subset_decode
#print axioms exact_projection
#print axioms promised_minimum
#print axioms certification_minimum
#print axioms arbitrary_bound
#print axioms coverage
end Discovery
