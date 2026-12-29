import Std

namespace Universality

-- Each common shear fixes one line on passive data. Two records with
-- distinct gains force its slope and intercept, even in a restricted family.
structure Line where
  slope : Int
  offset : Int
  deriving DecidableEq

def val (l : Line) (b : Int) := b*l.slope-l.offset

theorem two_points (l r : Line) (a b : Int) (h : a ≠ b)
    (ha : val l a = val r a) (hb : val l b = val r b) : l = r := by
  unfold val at *
  have e : (a-b)*l.slope = (a-b)*r.slope := by
    rw [Int.sub_mul, Int.sub_mul]
    omega
  have hs := (Int.mul_eq_mul_left_iff (by omega : a-b ≠ 0)).mp e
  rw [hs] at ha
  have ho : l.offset = r.offset := by omega
  cases l; cases r
  simp_all

-- Repeated indices include singleton and pair tests. No finiteness assumption.
theorem three_suffice {I : Type} (b c : I → Int) (allowed : Line → Prop) (i : I)
    (localFit : ∀ j k : I, ∃ l, allowed l ∧ val l (b i) = c i ∧
                  val l (b j) = c j ∧ val l (b k) = c k) :
    ∃ l, allowed l ∧ ∀ k, val l (b k) = c k := by
  by_cases h : ∃ j, b i ≠ b j
  · obtain ⟨j,hj⟩ := h
    obtain ⟨l,hl,hi,hj',_⟩ := localFit j j
    refine ⟨l,hl,fun k => ?_⟩
    obtain ⟨r,_,ri,rj,rk⟩ := localFit j k
    rw [two_points l r _ _ hj (hi.trans ri.symm) (hj'.trans rj.symm),rk]
  · obtain ⟨l,hl,hi,_⟩ := localFit i i
    refine ⟨l,hl,fun k => ?_⟩
    have heq : b i = b k := by exact Classical.byContradiction (fun ne => h ⟨k,ne⟩)
    obtain ⟨r,_,ri,rk,_⟩ := localFit k k
    rw [← heq] at rk ⊢
    exact hi.trans (ri.symm.trans rk)

-- u denotes the multiplier 2^degree. Q denotes x^degree.
def predC (u k b : Int) := (b-u)*k

theorem diagonal (b k u Q v : Int) :
    b*v + predC u k b*Q + k*(u*Q) = b*(v+k*Q) := by
  unfold predC
  rw [Int.sub_mul, Int.sub_mul, Int.mul_add, Int.mul_assoc b k,
      Int.mul_assoc u k, Int.mul_left_comm k u]
  omega

theorem response_line (q : Int → Int) (b z : Int)
    (h : z + q 2 = b*q 1) : val ⟨q 1,q 2⟩ b = z := by
  simp [val]
  omega

def A : Line := ⟨3,12⟩
def B : Line := ⟨4,32⟩
def C : Line := ⟨6,96⟩

theorem pairwise :
    (val A 20 = 48 ∧ val A 28 = 72) ∧
    (val B 20 = 48 ∧ val B 32 = 96) ∧
    (val C 28 = 72 ∧ val C 32 = 96) := by decide

def fits (b y : Int) (l : Line) (r : Int) :=
  y-r ≤ val l b ∧ val l b ≤ y+r
def compatible (l : Line) (r : Int) :=
  fits 20 48 l r ∧ fits 28 72 l r ∧ fits 32 96 l r

-- Any normalized additive shear v+q(x) gives l=(q(1),q(2)).
theorem arbitrary_lower (l : Line) (r : Int) (h : compatible l r) : 4 ≤ r := by
  simp [compatible,fits,val] at h
  omega

theorem no_global (l : Line) : ¬compatible l 0 := by
  intro h
  have := arbitrary_lower l 0 h
  omega

def repaired (x : Int) := 5*x*x*x-x*x
theorem arbitrary_upper :
    repaired 0 = 0 ∧ repaired 1 = 4 ∧ repaired 2 = 36 ∧
    compatible ⟨repaired 1,repaired 2⟩ 4 := by
  unfold compatible fits val
  decide

theorem catalog_lower (u k r : Int) (hu : u = 4 ∨ u = 8 ∨ u = 16)
    (h : compatible ⟨k,u*k⟩ r) : 8 ≤ r := by
  rcases hu with rfl | rfl | rfl <;> simp [compatible,fits,val] at h <;> omega

theorem catalog_upper : compatible B 8 := by
  unfold compatible fits val
  decide

-- A full local record determines the multiplier through D=C*u.
theorem identify (b u v k j : Int) (hb : 16 < b) (hu : u ≤ 16)
    (hk : 0 < k) (hc : predC u k b = predC v j b)
    (hd : predC u k b*u = predC v j b*v) : u = v ∧ k = j := by
  have pos : 0 < predC u k b := Int.mul_pos (by omega) hk
  rw [← hc] at hd
  have e := (Int.mul_eq_mul_left_iff (by omega : predC u k b ≠ 0)).mp hd
  subst v
  exact ⟨rfl,(Int.mul_eq_mul_left_iff (by omega : b-u ≠ 0)).mp hc⟩

theorem candidates (u k : Int) (h : u = 4 ∨ u = 8 ∨ u = 16)
    (hk : 1 ≤ k ∧ k ≤ 6) :
    (predC u k 20 = 48 ↔ (u = 4 ∧ k = 3) ∨ (u = 8 ∧ k = 4)) ∧
    (predC u k 28 = 72 ↔ (u = 4 ∧ k = 3) ∨ (u = 16 ∧ k = 6)) ∧
    (predC u k 32 = 96 ↔ (u = 8 ∧ k = 4) ∨ (u = 16 ∧ k = 6)) := by
  rcases h with rfl | rfl | rfl <;> simp [predC] <;> omega

-- Each Boolean selects the lower or higher D reading at one site.
-- A, B, C correspond to (2,3), (3,4), (4,6).
def grouping (x y z : Bool) :=
  let a := if x then B else A
  let b := if y then C else A
  let c := if z then C else B
  (a == b, a == c, b == c)
def ds (x y z : Bool) : Nat × Nat × Nat :=
  (if x then 384 else 192, if y then 1152 else 288, if z then 1536 else 768)
def targets (x y z : Bool) : Nat × Nat × Nat :=
  (20+48*(if x then 27 else 9), 28+72*(if y then 81 else 9), 32+96*(if z then 81 else 27))

theorem read_all (x y z a b c : Bool) :
    ds x y z = ds a b c ↔ x=a ∧ y=b ∧ z=c := by
  cases x <;> cases y <;> cases z <;> cases a <;> cases b <;> cases c <;> decide

-- On the all-distinct branch A,C,B, any missing reading changes the partition.
theorem partition_lower :
    grouping false true false = (false,false,false) ∧
    grouping true true false = (false,true,false) ∧
    grouping false false false = (true,false,false) ∧
    grouping false true true = (false,false,true) := by decide

theorem stop_early (z : Bool) : grouping false false z = (true,false,false) := by
  cases z <;> decide

theorem forecast_lower (x y z : Bool) :
    targets x y z ≠ targets (!x) y z ∧ targets x y z ≠ targets x (!y) z ∧
    targets x y z ≠ targets x y (!z) := by
  cases x <;> cases y <;> cases z <;> decide

-- Cost-optimal partition rule. Read X and follow the only possible partner.
-- If X=A test Y; if X=B test Z. Stop after two exactly when they match.
def stop (x y z : Bool) := if x then !z else !y
theorem adaptive_stop (x y z : Bool) (h : stop x y z = true) :
    grouping x y z = if x then (false,true,false) else (true,false,false) := by
  cases x <;> cases y <;> cases z <;> simp [stop] at h <;> decide

-- With X,Y measured, opposite Y values cannot both lead to a forced partition
-- for fixed X. Same statement for each of the other two partner choices.
def doneXY (x y : Bool) := grouping x y true == grouping x y false
def doneXZ (x z : Bool) := grouping x true z == grouping x false z
def doneYZ (y z : Bool) := grouping true y z == grouping false y z
theorem early_iff (i j : Bool) :
    doneXY i j = (!i && !j) ∧ doneXZ i j = (i && !j) ∧ doneYZ i j = (i && j) := by
  cases i <;> cases j <;> decide

-- Outside the catalog, q+h is indistinguishable at all specified probes.
def bump (x : Int) := x*(x-1)*(x-2)*(x-4)
theorem invisible (b : Int) (hb : 17 ≤ b) :
    b*bump 0 - bump 0 = 0 ∧ b*bump 1 - bump 2 = 0 ∧
    b*bump 2 - bump 4 = 0 ∧ b*bump 3 - bump 6 ≠ 0 := by
  have q : bump 3 = -6 := by decide
  have r : bump 6 = 240 := by decide
  rw [q,r]
  simp [bump]
  omega

#print axioms diagonal
#print axioms response_line
#print axioms adaptive_stop
#print axioms early_iff
#print axioms two_points
#print axioms three_suffice
#print axioms pairwise
#print axioms arbitrary_lower
#print axioms no_global
#print axioms arbitrary_upper
#print axioms catalog_lower
#print axioms catalog_upper
#print axioms identify
#print axioms candidates
#print axioms read_all
#print axioms partition_lower
#print axioms stop_early
#print axioms forecast_lower
#print axioms invisible
end Universality
