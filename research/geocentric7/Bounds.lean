import Std
namespace Bounds

abbrev Profile := Fin 4 × Fin 4
abbrev Query := Fin 6
/-- First three questions test the first context. False means information. -/
def ans (p : Profile) (q : Query) : Bool :=
  decide (q.val % 3 < if q.val < 3 then p.1.val else p.2.val)

inductive Tree where
  | leaf (v : Profile)
  | ask (q : Query) (child : Bool → Tree)

def depth : Tree → Nat
  | .leaf _ => 0
  | .ask _ f => 1 + max (depth (f false)) (depth (f true))

/-- Capacity k counts one plus the remaining lies. Zero removes a candidate. -/
def dec (p : Profile) (q : Query) (b : Bool) (k : Nat) :=
  if ans p q = b then k else k - 1

def safe : Tree → Profile → Nat → Prop
  | .leaf v, p, k => k = 0 ∨ v = p
  | .ask q f, p, k => ∀ b, safe (f b) p (dec p q b k)

def center : Profile := (1,1)
def near (i : Fin 4) : Profile :=
  if i = 0 then (0,1) else if i = 1 then (2,1) else if i = 2 then (1,0) else (1,2)

def total (k : Fin 4 → Nat) := k 0 + k 1 + k 2 + k 3
def after (k : Fin 4 → Nat) (q : Query) (i : Fin 4) :=
  dec (near i) q (ans center q) (k i)

/-- Each question can consume at most one neighbor's capacity. -/
theorem budget (k : Fin 4 → Nat) (q : Query) : total k ≤ total (after k q) + 1 := by
  have h : q = 0 ∨ q = 1 ∨ q = 2 ∨ q = 3 ∨ q = 4 ∨ q = 5 :=
    (by decide : ∀ j : Query, j = 0 ∨ j = 1 ∨ j = 2 ∨ j = 3 ∨ j = 4 ∨ j = 5) q
  rcases h with rfl|rfl|rfl|rfl|rfl|rfl <;> simp (config := {decide := true}) only [total, after, dec, if_true, if_false] <;> omega

theorem child_lt (q : Query) (f : Bool → Tree) (b : Bool) :
    depth (f b) < depth (.ask q f) := by
  cases b <;> simp [depth] <;> omega

theorem oneLeft (t : Tree) (i : Fin 4) (k : Nat) (hk : k > 0)
    (c : safe t center 2) (n : safe t (near i) k) : 2 ≤ depth t := by
  have ne : center ≠ near i := (by decide : ∀ j : Fin 4, center ≠ near j) i
  cases t with
  | leaf v => simp [safe, Nat.ne_of_gt hk] at c n; exact False.elim (ne (c.symm.trans n))
  | ask q f =>
    let b := ans (near i) q
    have h₁ := c b
    have h₂ := n b
    have left := child_lt q f b
    have hc : dec center q b 2 ≠ 0 := by unfold dec; split <;> decide
    have hn : dec (near i) q b k ≠ 0 := by simp [dec, b, Nat.ne_of_gt hk]
    cases e : f b with
    | leaf v =>
      rw [e] at h₁ h₂
      simp [safe, hc, hn] at h₁ h₂
      exact False.elim (ne (h₁.symm.trans h₂))
    | ask j g => rw [e, depth] at left; omega

/-- Follow the truthful path of the center. With a spare lie and one
    surviving neighbor, the very last answer can still be challenged. -/
theorem lower (t : Tree) (k : Fin 4 → Nat) (r : Nat) (hr : r ≤ 1)
    (hc : safe t center (r+1)) (hn : ∀ i, safe t (near i) (k i))
    (pos : total k > 0) : total k + r ≤ depth t := by
  have alive (k : Fin 4 → Nat) (pos : total k > 0) : ∃ i, k i > 0 := by
    apply Classical.byContradiction; intro h
    have z : ∀ i, k i = 0 := fun i => Nat.eq_zero_of_not_pos (fun hi => h ⟨i,hi⟩)
    simp [total,z] at pos
  induction t generalizing k with
  | leaf v =>
    obtain ⟨i,hi⟩ := alive k pos
    have ne := (by decide : ∀ j : Fin 4, center ≠ near j) i
    have h := hn i
    simp [safe, Nat.ne_of_gt hi] at hc h
    exact False.elim (ne (hc.symm.trans h))
  | ask q f ih =>
    let b := ans center q
    have left := child_lt q f b
    have bound := budget k q
    by_cases hp : total (after k q) > 0
    · have c : safe (f b) center (r+1) := by simpa [dec,b] using hc b
      have n : ∀ j, safe (f b) (near j) (after k q j) := fun j => hn j b
      have step := ih b (after k q) c n hp
      omega
    · by_cases e : r = 0
      · omega
      have er : r = 1 := by omega
      subst r
      obtain ⟨i,hi⟩ := alive k pos
      have last := oneLeft (.ask q f) i (k i) hi hc (hn i)
      omega

theorem clean_min (t : Tree) (h : ∀ p, safe t p 1) : 4 ≤ depth t :=
  lower t (fun _ => 1) 0 (by decide) (h center) (fun i => h (near i)) (by decide)

theorem robust_min (t : Tree) (h : ∀ p, safe t p 2) : 9 ≤ depth t :=
  lower t (fun _ => 2) 1 (by decide) (h center) (fun i => h (near i)) (by decide)

end Bounds

namespace Bounds

/-- Verify every consistent pair, falling back to the ordinary tree once
    disagreement consumes the only possible error. -/
def guardTree : Tree → Tree
  | .leaf p => .leaf p
  | .ask q f => .ask q fun x => .ask q fun y =>
      if x = y then guardTree (f x) else .ask q f

theorem zero (t : Tree) (p : Profile) : safe t p 0 := by
  induction t with
  | leaf v => simp [safe]
  | ask q f ih =>
    intro b
    have e : dec p q b 0 = 0 := by unfold dec; split <;> rfl
    rw [e]
    exact ih b

theorem clean (q : Query) (f : Bool → Tree) (p : Profile) :
    safe (.ask q f) p 1 ↔ safe (f (ans p q)) p 1 := by
  constructor
  · intro h
    simpa [dec] using h (ans p q)
  · intro h b
    by_cases e : ans p q = b
    · subst b; simpa [dec] using h
    · simpa [dec,e] using zero (f b) p

theorem guarded (t : Tree) (p : Profile) (h : safe t p 1) :
    safe (guardTree t) p 2 := by
  induction t with
  | leaf v => simpa [guardTree,safe] using h
  | ask q f ih =>
    have yes := ih (ans p q) ((clean q f p).mp h)
    rw [guardTree]
    intro x y
    cases a : ans p q <;> cases x <;> cases y <;>
      simp [dec,a,zero] at yes ⊢ <;> assumption

def pick (hi lo : Bool) : Fin 4 :=
  if hi then (if lo then 3 else 2) else (if lo then 1 else 0)

def policy : Tree :=
  .ask 1 fun x => .ask (if x then 2 else 0) fun y =>
    .ask 4 fun z => .ask (if z then 5 else 3) fun w => .leaf (pick x y, pick z w)

theorem clean_attained (p : Profile) : safe policy p 1 := by
  simp only [policy,clean]
  rw [safe]
  exact (by decide : ∀ a b : Fin 4, 1 = 0 ∨
    (pick (ans (a,b) 1) (ans (a,b) (if ans (a,b) 1 then 2 else 0)),
     pick (ans (a,b) 4) (ans (a,b) (if ans (a,b) 4 then 5 else 3))) = (a,b)) p.1 p.2

theorem robust_attained (p : Profile) : safe (guardTree policy) p 2 :=
  guarded policy p (clean_attained p)

set_option maxRecDepth 4096 in
theorem sizes : depth policy = 4 ∧ depth (guardTree policy) = 9 := by decide

#print axioms clean_min
#print axioms robust_min
#print axioms clean_attained
#print axioms robust_attained
#print axioms sizes
end Bounds
