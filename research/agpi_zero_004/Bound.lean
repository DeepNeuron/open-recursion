import Std

namespace Bound
-- World numbers 0 .. 2^n - 1 encode n-bit strings. A leaf returns
-- none on an alarm. Each internal node asks any predicate of the world.
inductive Tree where
  | stop (out : Option Nat)
  | ask (q : Nat → Bool) (children : Bool → Tree)

def depth : Tree → Nat
  | .stop _ => 0
  | .ask _ c => max (depth (c false)) (depth (c true)) + 1

def output : Tree → Nat → Option Nat
  | .stop out, _ => out
  | .ask q c, y => output (c (q y)) y

-- In world x, answering as world y forces precisely y's honest leaf.
-- Count disagreements on the path actually followed, even when adaptive.
def price : Tree → Nat → Nat → Nat
  | .stop _, _, _ => 0
  | .ask q c, x, y => (q x != q y).toNat + price (c (q y)) x y

theorem bounded (t : Tree) (x y : Nat) : price t x y ≤ depth t := by
  induction t with
  | stop => simp [price, depth]
  | ask q c ih =>
    have h := ih (q y)
    simp only [price, depth]
    cases ey : q y <;> rw [ey] at h <;> cases q x <;> simp <;> omega

def Separated (t : Tree) (xs : List Nat) (k : Nat) :=
  ∀ x ∈ xs, ∀ y ∈ xs, x ≠ y → k < price t x y

-- Only the special attack "imitate another world" is needed.
theorem necessary (t : Tree) (xs : List Nat) (k : Nat)
    (clean : ∀ x ∈ xs, output t x = some x)
    (alarm : ∀ x ∈ xs, ∀ y ∈ xs, 0 < price t x y →
      price t x y ≤ k → output t y = none) : Separated t xs k := by
  have same (u : Tree) (x y : Nat) (h : price u x y = 0) :
      output u x = output u y := by
    induction u with
    | stop => rfl
    | ask q c ih =>
      simp only [price] at h
      have e : q x = q y := by
        cases ex : q x <;> cases ey : q y <;> simp [ex, ey] at h ⊢
      simp only [output, e]
      exact ih _ (by omega)
  intro x hx y hy ne
  have pos : 0 < price t x y := by
    apply Classical.byContradiction
    intro h
    have eq := same t x y (by omega)
    rw [clean x hx, clean y hy] at eq
    exact ne (Option.some.inj eq)
  apply Classical.byContradiction
  intro h
  have eq := alarm x hx y hy pos (by omega)
  rw [clean y hy] at eq
  contradiction

theorem splitSize (q : Nat → Bool) (xs : List Nat) :
    (xs.filter (fun x => !(q x))).length + (xs.filter q).length = xs.length := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    cases e : q x <;> simp [e] <;> omega

theorem capacity (t : Tree) (xs : List Nat) (k d : Nat) (nd : xs.Nodup)
    (sep : Separated t xs k) (h : depth t ≤ d) :
    xs.length ≤ 2^(d-k) := by
  induction d generalizing t xs
  all_goals
    by_cases low : depth t ≤ k
    · have small : xs.length ≤ 1 := by
        match xs with
        | [] => simp
        | [_] => simp
        | x :: y :: zs =>
          have ne : x ≠ y := fun e => (List.nodup_cons.mp nd).1 (by simp [e])
          have := sep x (by simp) y (by simp) ne
          have := bounded t x y
          omega
      exact Nat.le_trans small (Nat.pow_pos (by decide))
  · omega
  · rename_i d ih
    cases t with
    | stop => simp [depth] at low
    | ask q c =>
      simp only [depth] at h low
      have child (b : Bool) (p : Nat → Bool) (hp : ∀ x, p x = true → q x = b) :
          (xs.filter p).length ≤ 2^(d-k) := by
        apply ih (c b) _ (List.filter_sublist.nodup nd)
        · intro x hx y hy ne
          obtain ⟨mx, px⟩ := List.mem_filter.mp hx
          obtain ⟨my, py⟩ := List.mem_filter.mp hy
          have := sep x mx y my ne
          simpa [price, hp x px, hp y py] using this
        · cases b <;> omega
      have a := child false (fun x => !(q x)) (by simp)
      have b := child true q (by simp)
      have s := splitSize q xs
      rw [show d+1-k = d-k+1 by omega, Nat.pow_succ]
      omega

theorem lower (t : Tree) (n k : Nat) (pos : 0 < n)
    (clean : ∀ x ∈ List.range (2^n), output t x = some x)
    (alarm : ∀ x ∈ List.range (2^n), ∀ y ∈ List.range (2^n),
      0 < price t x y → price t x y ≤ k → output t y = none) :
    n+k ≤ depth t := by
  have h := capacity t _ k _ List.nodup_range (necessary _ _ _ clean alarm) (Nat.le_refl _)
  rw [List.length_range] at h
  apply Classical.byContradiction
  intro bad
  have step : 2^(depth t - k + 1) ≤ 2^n := Nat.pow_le_pow_right (by decide) (by omega)
  have one : 1 ≤ 2^(depth t - k) := Nat.pow_pos (by decide)
  rw [Nat.pow_succ] at step
  omega

#print axioms lower
end Bound
