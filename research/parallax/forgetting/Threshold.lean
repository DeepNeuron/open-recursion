import Std

namespace Threshold
variable {S P : Type}

private theorem length_le [DecidableEq P] (xs ys : List P) (nd : xs.Nodup)
    (sub : ∀ x ∈ xs, x ∈ ys) : xs.length ≤ ys.length := by
  induction xs generalizing ys with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨hx, nt⟩ := List.nodup_cons.mp nd
    have mem := sub x (by simp)
    have bound := ih (ys.erase x) nt (by
      intro y hy
      have ne : y ≠ x := fun eq => hx (eq ▸ hy)
      exact (List.mem_erase_of_ne ne).mpr (sub y (by simp [hy])))
    rw [List.length_erase_of_mem mem] at bound
    have nonempty : 0 < ys.length := by
      cases ys <;> simp_all
    simp only [List.length_cons]
    omega

def total (rows : List S) (cost : S → Nat) := (rows.map cost).sum

/-- If we omit exactly one policy p, a row costs zero unless its chosen
    zero-loss oracle policy was p. No uniqueness of the oracle is needed. -/
def remaining (owner : S → P) (safeCost : S → Nat) (rows : List S) :=
  (rows.filter fun s => decide (safeCost s = 0)).map owner

private theorem account (owner : S → P) (c : S → Nat) (rows : List S)
    (safe : ∀ s ∈ rows, c s ≤ 1) :
    (remaining owner c rows).length + total rows c ≤ rows.length := by
  induction rows with
  | nil => simp [total, remaining]
  | cons s ss ih =>
    have hs := safe s (by simp)
    have ht := ih (fun x h => safe x (by simp [h]))
    unfold remaining total at *
    by_cases e : c s = 0 <;> simp [e] at * <;> omega

private theorem hit (c : S → Nat) (rows : List S) (h : 0 < total rows c) :
    ∃ s ∈ rows, 0 < c s := by
  induction rows with
  | nil => simp [total] at h
  | cons s ss ih =>
    by_cases e : c s = 0
    · have tail : 0 < total ss c := by simpa [total, e] using h
      obtain ⟨x,hx,pos⟩ := ih tail
      exact ⟨x, by simp [hx], pos⟩
    · exact ⟨s, by simp, by omega⟩

/-- k labels among k+1 policies. off p s is the best remaining cost on
    row s after omitting p. If the best total forces a 2 but dropping q is
    safe, the latter costs at least 3 and every other omission costs > 0. -/
theorem oneOmission [DecidableEq P] (rows : List S) (other : List P) (q : P)
    (owner : S → P) (off : P → S → Nat)
    (nd : other.Nodup) (outside : q ∉ other)
    (oracle : ∀ p s, owner s ≠ p → off p s = 0)
    (positive : ∀ p ∈ other, 0 < total rows (off p))
    (safe : ∀ s ∈ rows, off q s ≤ 1) (strict : 3 ≤ total rows (off q)) :
    other.length + 3 ≤ rows.length := by
  have bound := account owner (off q) rows safe
  have sub : ∀ p ∈ other, p ∈ remaining owner (off q) rows := by
    intro p hp
    obtain ⟨s,hs,c⟩ := hit _ _ (positive p hp)
    have eq : owner s = p := by
      apply Classical.byContradiction
      intro ne
      have := oracle p s ne
      omega
    have ne : owner s ≠ q := fun h => outside (by rw [← h, eq]; exact hp)
    exact List.mem_map.mpr ⟨s, List.mem_filter.mpr ⟨hs, by simp [oracle q s ne]⟩, eq⟩
  have := length_le _ _ nd sub
  omega

/-- Each row has an available policy in the menu with loss at most 1.
    The sum of those row costs is bounded by fuel. -/
def Fits (loss : S → P → Nat) (menu : List P) : List S → Nat → Prop
  | [], _ => True
  | s :: ss, fuel => ∃ p ∈ menu, loss s p ≤ 1 ∧ loss s p ≤ fuel ∧
                     Fits loss menu ss (fuel - loss s p)

variable {loss : S → P → Nat} {menu larger : List P} {rows : List S} {fuel : Nat}

private theorem widen (ok : Fits loss menu rows fuel) (sub : ∀ p ∈ menu, p ∈ larger) :
    Fits loss larger rows fuel := by
  induction rows generalizing fuel with
  | nil => trivial
  | cons s ss ih =>
    obtain ⟨p,h,a,b,c⟩ := ok
    exact ⟨p, sub _ h, a, b, ih c⟩

private theorem prepend (owner : S → P) (free : ∀ s, loss s (owner s) = 0)
    (front : List S) (ok : Fits loss menu rows fuel) :
    Fits loss (front.map owner ++ menu) (front ++ rows) fuel := by
  induction front with
  | nil => exact ok
  | cons s ss ih =>
    simp only [List.map_cons, List.cons_append]
    refine ⟨owner s, by simp, by simp [free], by simp [free], ?_⟩
    rw [free, Nat.sub_zero]
    exact widen ih (by intro p hp; exact List.mem_cons_of_mem _ hp)

/-- Reuse one safe policy on a colliding pair. Spend one oracle label
    on each of the other rows, for a total cost of at most two. -/
private theorem cheapOrDistinct (owner safe : S → P) (free : ∀ s, loss s (owner s) = 0)
    (low : ∀ s ∈ rows, loss s (safe s) ≤ 1) :
    (rows.map safe).Nodup ∨
    ∃ plans : List P, plans.length < rows.length ∧ Fits loss plans rows 2 := by
  induction rows with
  | nil => exact .inl (by simp)
  | cons s ss ih =>
    have tail := ih (fun t h => low t (by simp [h]))
    rcases tail with nd | ⟨plans,size,ok⟩
    · by_cases dup : safe s ∈ ss.map safe
      · right
        obtain ⟨t,ht,eq⟩ := List.mem_map.mp dup
        have a := low s (by simp)
        have b := low t (by simp [ht])
        obtain ⟨xs,ys,split⟩ := List.append_of_mem ht
        subst ss
        refine ⟨xs.map owner ++ (safe t :: ys.map owner), by simp, ?_⟩
        refine ⟨safe s, by simp [eq], a, by omega, ?_⟩
        apply prepend owner free
        refine ⟨safe t, by simp, b, by omega, ?_⟩
        have z : Fits loss [] [] (2 - loss s (safe s) - loss t (safe t)) := trivial
        have w := prepend owner free ys z
        simp only [List.append_nil] at w
        exact widen w (by intro p hp; exact List.mem_cons_of_mem _ hp)
      · left
        exact List.nodup_cons.mpr ⟨dup, nd⟩
    · right
      refine ⟨owner s :: plans, by simp [size], ?_⟩
      refine ⟨owner s, by simp, by simp [free], by simp [free], ?_⟩
      rw [free, Nat.sub_zero]
      exact widen ok (by intro p hp; exact List.mem_cons_of_mem _ hp)

/-- For ANY policy space, a strict conflict needs at least k+2 rows.
    A mean optimum with a severe outcome costs at least 2, so in a
    strict conflict no safe menu costing at most 2 can fit the budget. -/
theorem anyMenu [DecidableEq P] (k : Nat) (owner safe : S → P)
    (free : ∀ s, loss s (owner s) = 0) (low : ∀ s ∈ rows, loss s (safe s) ≤ 1)
    (available : ∀ s ∈ rows, safe s ∈ menu) (size : menu.length ≤ k)
    (strict : ∀ plans : List P, plans.length ≤ k → ¬ Fits loss plans rows 2) :
    k + 2 ≤ rows.length := by
  have many : k < rows.length := by
    apply Nat.lt_of_not_ge
    intro small
    have z : Fits loss [] [] 2 := trivial
    have w := prepend owner free rows z
    simp only [List.append_nil] at w
    exact strict _ (by simpa using small : (rows.map owner).length ≤ k) w
  rcases cheapOrDistinct owner safe free low with nd | ⟨plans,smaller,ok⟩
  · have bound := length_le _ menu nd (by
      intro p hp
      obtain ⟨s, hs, rfl⟩ := List.mem_map.mp hp
      exact available s hs)
    rw [List.length_map] at bound
    omega
  · by_cases e : plans.length ≤ k
    · exact (strict _ e ok).elim
    · omega

#print axioms oneOmission
#print axioms anyMenu
end Threshold
