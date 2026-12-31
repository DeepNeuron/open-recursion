import Invention
namespace Imperfect
open Invention
set_option maxRecDepth 8192
set_option maxHeartbeats 4000000

-- One row per retained detector, pulled backwards. If there are only
-- three detectors, no target fault may influence two of them.
def total (xs : List Nat) := (xs.map wt).sum

inductive SafePull : List Nat → List Gate → List Nat → Prop
  | nil (xs) : SafePull xs [] xs
  | more {xs gs ys} (g : Gate) (limited : xs.countP (fun x => x.testBit g.t) ≤ 1)
      (next : SafePull (xs.map (back g)) gs ys) : SafePull xs (g :: gs) ys

theorem toggle (x : Nat) (hx : x ∈ masks) (g : Gate) :
    back g x ∈ masks ∧ wt (back g x) ≤ wt x + (if x.testBit g.t then 1 else 0) := by
  unfold back
  split
  · have hh : ∀ i ∈ sites, 2^i < 2^7 := by decide
    constructor
    · exact List.mem_range.mpr (Nat.xor_lt_two_pow (List.mem_range.mp hx) (hh _ g.hc))
    · apply Nat.le_trans _ (growth x hx g.c g.hc).2
      apply List.countP_mono_left
      intro i _ h
      simp only [add, Nat.testBit_xor, Nat.testBit_or, Nat.testBit_two_pow] at *
      cases e : x.testBit i <;> simp [e] at h ⊢
      exact h
  · exact ⟨hx, by omega⟩

theorem spend (xs : List Nat) (g : Gate) (ok : ∀ x ∈ xs, x ∈ masks) :
    total (xs.map (back g)) ≤ total xs + xs.countP (fun x => x.testBit g.t) := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih =>
    have a := (toggle x (ok x (by simp)) g).2
    have b := ih (fun y hy => ok y (by simp [hy]))
    simp only [total, List.map_cons, List.sum_cons, List.countP_cons] at b ⊢
    omega

theorem charge {xs ys : List Nat} {gs : List Gate} (s : SafePull xs gs ys)
    (ok : ∀ x ∈ xs, x ∈ masks) :
    total ys ≤ total xs + gs.length ∧ ys.length = xs.length := by
  induction s with
  | nil => simp
  | @more xs gs ys g limited _ ih =>
    have bound := spend xs g ok
    have aux : ∀ z ∈ xs.map (back g), z ∈ masks := by
      intro z hz
      obtain ⟨x,hx,rfl⟩ := List.mem_map.mp hz
      exact (toggle x (ok x hx) g).1
    have next := ih aux
    simp only [List.length_map, List.length_cons] at next ⊢
    omega

theorem triple {xs ys : List Nat} {gs : List Gate} (s : SafePull xs gs ys)
    (size : xs.length = 3) (unit : ∀ x ∈ xs, x ∈ single)
    (valid : ∀ y ∈ ys, y ∈ raw) : 6 ≤ gs.length := by
  have one : ∀ x ∈ single, x ∈ masks ∧ wt x = 1 := by decide
  have heavy : ∀ x ∈ raw, 3 ≤ wt x := by decide
  have start (l : List Nat) (h : ∀ x ∈ l, x ∈ single) : total l = l.length := by
    induction l with
    | nil => rfl
    | cons x l ih =>
      have a := (one x (h x (by simp))).2
      have b := ih (fun y hy => h y (by simp [hy]))
      simp only [total, List.map_cons, List.sum_cons, List.length_cons] at b ⊢
      omega
  have finish (l : List Nat) (h : ∀ y ∈ l, y ∈ raw) : 3*l.length ≤ total l := by
    induction l with
    | nil => simp
    | cons x l ih =>
      have a := heavy x (h x (by simp))
      have b := ih (fun y hy => h y (by simp [hy]))
      simp only [total, List.map_cons, List.sum_cons, List.length_cons] at b ⊢
      omega
  have h1 := start xs unit
  have h2 := finish ys valid
  have h3 := charge s (fun x hx => (one x (unit x hx)).1)
  omega

-- A site's score counts how many of the seven input lines it detects.
-- One forward gate can change only one score. Floor scores at three
-- to bound even a gate that raises a previously zero score to seven.
def potential (l : List Nat) := (l.map (max 3)).sum
inductive Evolution : Nat → List Nat → List Nat → Prop
  | zero (scores) : Evolution 0 scores scores
  | gate {n left right old new final} (cap : new ≤ 7)
      (next : Evolution n (left ++ new :: right) final) :
      Evolution (n+1) (left ++ old :: right) final

theorem rise (left right : List Nat) (x y : Nat) (h : y ≤ 7) :
    potential (left ++ y :: right) ≤ potential (left ++ x :: right) + 4 := by
  induction left with
  | nil => simp only [List.nil_append, potential, List.map_cons, List.sum_cons]; omega
  | cons a l ih =>
    simp only [potential, List.cons_append, List.map_cons, List.sum_cons] at ih ⊢
    omega

theorem incidence {n : Nat} {start finish : List Nat}
    (e : Evolution n start finish) :
    potential finish ≤ potential start + 4*n := by
  induction e with
  | zero => simp
  | @gate n left right old new final cap _ ih =>
    have := rise left right old new cap
    omega

theorem minimum {panel : Nat} {xs ys start finish : List Nat} {gs : List Gate}
    (hm : panel ∈ masks) (k : 3 ≤ wt panel)
    (scores : Evolution gs.length start finish)
    (initial : potential start = 3 * wt panel) (coverage : 21 ≤ potential finish)
    (three : wt panel = 3 → SafePull xs gs ys ∧ xs.length = 3 ∧
      (∀ x ∈ xs, x ∈ single) ∧ (∀ y ∈ ys, y ∈ raw)) :
    13 ≤ price panel + gs.length := by
  have rate := prices panel hm
  unfold tariff at rate
  have hc := incidence scores
  by_cases t : wt panel = 3
  · obtain ⟨s, size, unit, valid⟩ := three t
    have := triple s size unit valid
    omega
  · omega

#print axioms triple
#print axioms incidence
#print axioms minimum
end Imperfect
