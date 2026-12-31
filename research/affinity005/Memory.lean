import Std

/- Affinity V. Histories are chronological. All bounds concern natural numbers.
   The policy has no readout for the word itself. -/
namespace AffinityV
inductive Event where
  | A | B
  deriving DecidableEq, Repr
open Event
abbrev Word := List Event

def na : Word → Nat
  | [] => 0
  | A :: t => na t + 1
  | B :: t => na t

def nb : Word → Nat
  | [] => 0
  | A :: t => nb t
  | B :: t => nb t + 1

def area : Word → Nat
  | [] => 0
  | A :: t => area t + nb t
  | B :: t => area t

structure State where
  x : Nat
  y : Nat
  z : Nat
  deriving DecidableEq, Repr

def step (s : State) : Event → State
  | A => { s with x := s.x + 1 }
  | B => { s with y := s.y + 1, z := s.z + s.x }

def run (w : Word) (s : State := ⟨0,0,0⟩) := w.foldl step s

theorem replay (w : Word) (s : State) :
    run w s = ⟨s.x + na w, s.y + nb w, s.z + s.x * nb w + area w⟩ := by
  induction w generalizing s with
  | nil => simp [run, na, nb, area]
  | cons e t ih =>
    change run t (step s e) = _
    rw [ih]
    cases e <;> simp [step, na, nb, area, Nat.add_mul, Nat.mul_add] <;> omega

theorem from_zero (w : Word) : run w = ⟨na w, nb w, area w⟩ := by
  simp [replay]

theorem append_area (p q : Word) :
    area (p ++ q) = area p + na p * nb q + area q := by
  have h : run (p ++ q) = run q (run p) := by simp [run]
  rw [from_zero, from_zero, replay] at h
  exact congrArg State.z h

-- The complete binary choices recover the three thresholds.
def policy (s : State) (read : State → Nat) (cost : Nat) : Prop := cost ≤ read s

theorem policy_iff (s t : State) :
    (∀ f ∈ [State.x, State.y, State.z], ∀ c, policy s f c ↔ policy t f c) ↔ s = t := by
  constructor
  · intro h
    have eq (f : State → Nat) (hf : f ∈ [State.x, State.y, State.z]) : f s = f t :=
      Nat.le_antisymm ((h f hf _).mp (Nat.le_refl _)) ((h f hf _).mpr (Nat.le_refl _))
    have hx := eq State.x (by simp)
    have hy := eq State.y (by simp)
    have hz := eq State.z (by simp)
    cases s; cases t; simp_all
  · rintro rfl; simp

theorem bound (w : Word) : area w ≤ na w * nb w := by
  induction w with
  | nil => simp [area]
  | cons e w ih =>
    cases e <;> simp [area, na, nb, Nat.add_mul, Nat.mul_add] <;> omega

-- Fill any rectangle by putting A first if a whole row fits, B first otherwise.
theorem fill (a b z : Nat) (h : z ≤ a*b) :
    ∃ w : Word, na w = a ∧ nb w = b ∧ area w = z := by
  match a, b with
  | 0, 0 => exact ⟨[], rfl, rfl, by simp [area]; omega⟩
  | 0, b+1 =>
    simp at h
    obtain ⟨w, x, y, u⟩ := fill 0 b 0 (by simp)
    exact ⟨B :: w, x, by simp [nb,y], by simp [area,u,h]⟩
  | a+1, b =>
    by_cases hb : b ≤ z
    · rw [Nat.add_mul, Nat.one_mul] at h
      obtain ⟨w,x,y,u⟩ := fill a b (z-b) (by omega)
      exact ⟨A :: w, by simp [na,x], y, by simp [area,u,y]; omega⟩
    · cases b with
      | zero => omega
      | succ b =>
        obtain ⟨w,x,y,u⟩ := fill (a+1) b z (by rw [Nat.add_mul, Nat.one_mul]; omega)
        exact ⟨B :: w, x, by simp [nb,y], u⟩
termination_by a+b

-- Fix the A with l preceding and r following As, and k subsequent Bs.
def Cut (l r b z k : Nat) : Prop :=
  ∃ p q : Word, na p = l ∧ na q = r ∧ nb p + nb q = b ∧ nb q = k ∧
    area (p ++ A :: q) = z

theorem delete_A (p q : Word) :
    area (p ++ A :: q) = area (p ++ q) + nb q := by
  simp [append_area, area, nb, Nat.add_assoc]

theorem cut_iff (l r b z k : Nat) :
    Cut l r b z k ↔ k ≤ b ∧ (l+1)*k ≤ z ∧ z ≤ l*b + (r+1)*k := by
  constructor
  · rintro ⟨p,q,rfl,rfl,rfl,rfl,rfl⟩
    have hp := bound p
    have hq := bound q
    simp only [append_area, area, nb, Nat.add_mul, Nat.mul_add, Nat.one_mul]
    omega
  · rintro ⟨hk,lo,hi⟩
    have hcap : l * (b-k) + l*k = l*b := by
      rw [← Nat.mul_add, Nat.sub_add_cancel hk]
    simp only [Nat.add_mul, Nat.one_mul] at lo hi
    let d := z - (l*k+k)
    let u := min d (l*(b-k))
    obtain ⟨p,x,y,hp⟩ := fill l (b-k) u (Nat.min_le_right _ _)
    obtain ⟨q,v,w,hq⟩ := fill r k (d-u) (by unfold u d; omega)
    refine ⟨p,q,x,v,by omega,w,?_⟩
    simp only [append_area, area, nb, x, w, hp, hq]
    unfold u d
    omega

theorem collision : run [A,A,B,B,A,B] = run [A,B,A,A,B,B] := by decide

theorem no_decoder (decode : State → Word) :
    ¬ ∀ w, decode (run w) = w := by
  intro h
  have he := h [A,A,B,B,A,B]
  rw [collision, h] at he
  contradiction

theorem persistent (u v : Word) (h : run u = run v) (future : Word) :
    run (u ++ future) = run (v ++ future) := by
  change u.foldl step _ = v.foldl step _ at h
  simp only [run, List.foldl_append, h]

theorem first_effect (k : Nat) : Cut 0 2 3 7 k ↔ k = 3 := by
  rw [cut_iff]
  omega

theorem second_effect (k : Nat) : Cut 1 1 3 7 k ↔ k = 2 ∨ k = 3 := by
  rw [cut_iff]
  omega

theorem inherited : run [A,B] = run [B,A] ⟨0,0,1⟩ := by decide

-- State precisely what the threshold and the ablation readouts mean.
theorem append_counts (p q : Word) :
    na (p ++ q) = na p + na q ∧ nb (p ++ q) = nb p + nb q := by
  have h : run (p ++ q) = run q (run p) := by simp [run]
  rw [from_zero, from_zero, replay] at h
  exact ⟨congrArg State.x h, congrArg State.y h⟩

def PossibleLoss (l r b z k : Nat) : Prop :=
  ∃ p q : Word, na p = l ∧ na q = r ∧
    run (p ++ A :: q) = ⟨l+1+r, b, z⟩ ∧
    (run (p ++ q)).z + k = z

theorem loss_iff (l r b z k : Nat) :
    PossibleLoss l r b z k ↔ k ≤ b ∧ (l+1)*k ≤ z ∧ z ≤ l*b + (r+1)*k := by
  rw [← cut_iff]
  simp only [PossibleLoss, Cut, from_zero, State.mk.injEq, (append_counts _ _).1,
    (append_counts _ _).2, na, nb, delete_A]
  constructor
  · rintro ⟨p,q,x,y,⟨_,v,w⟩,u⟩
    exact ⟨p,q,x,y,v,by omega,w⟩
  · rintro ⟨p,q,x,y,v,w,u⟩
    exact ⟨p,q,x,y,⟨by omega,v,u⟩,by omega⟩

-- For the first A, a large area can force every B to follow it.
theorem first_full (r b z k : Nat) (h : (1+r)*b < z) (hk : PossibleLoss 0 r (b+1) z k) :
    k = b+1 := by
  rw [loss_iff] at hk
  have ht := hk.2.2
  simp only [Nat.zero_mul, Nat.zero_add, Nat.add_comm r 1] at ht
  apply Classical.byContradiction
  intro hn
  have hs := Nat.mul_le_mul_left (1+r) (show k ≤ b by omega)
  omega

-- An exact positive area forces A₁ before the final B.
theorem forced_order (r b z k : Nat) (h : 0 < z) (hk : PossibleLoss 0 r b z k) :
    0 < k := by
  rw [loss_iff] at hk
  apply Classical.byContradiction
  intro hn
  have he : k = 0 := by omega
  simp [he] at hk
  omega

-- Every mixed history has a different history compatible with a
-- clean transfer reading if a one-unit measurement error is allowed.
theorem one_error (w : Word) (ha : 0 < na w) (hb : 0 < nb w) :
    ∃ v : Word, v ≠ w ∧ na v = na w ∧ nb v = nb w ∧
      (area v + 1 = area w ∨ area w + 1 = area v) := by
  by_cases hz : area w = 0
  · obtain ⟨v,x,y,u⟩ := fill _ _ 1 (Nat.mul_pos ha hb)
    refine ⟨v,?_,x,y,Or.inr (by omega)⟩
    intro he
    rw [he] at u
    omega
  · obtain ⟨v,x,y,u⟩ := fill (na w) (nb w) (area w - 1)
      (Nat.le_trans (Nat.sub_le _ _) (bound w))
    refine ⟨v,?_,x,y,Or.inl (by omega)⟩
    intro he
    rw [he] at u
    omega

-- An unrestricted test class still cannot separate histories with the
-- same state. Conversely any target constant on those classes factors.
theorem recoverable_iff {T : Type} [Inhabited T] (target : Word → T) :
    (∃ decode : State → T, ∀ w, decode (run w) = target w) ↔
      ∀ u v, run u = run v → target u = target v := by
  classical
  constructor
  · rintro ⟨d,h⟩ u v e
    rw [← h u, ← h v, e]
  · intro h
    refine ⟨fun s => if e : ∃ w, run w = s then target e.choose else default, ?_⟩
    intro w
    have e : ∃ u, run u = run w := ⟨w,rfl⟩
    simp only [dif_pos e]
    exact h _ _ e.choose_spec

-- At cost 5 both histories verify. Removing A₁ always reverses that
-- choice. Removing A₂ reverses it in only one of the two histories.
theorem first_necessary (p q : Word) (x : na p = 0) (y : na q = 2)
    (h : run (p ++ A :: q) = ⟨3,3,7⟩) :
    policy (run (p ++ A :: q)) State.z 5 ∧ ¬ policy (run (p ++ q)) State.z 5 := by
  have e : (run (p ++ q)).z + nb q = 7 := by
    rw [from_zero, delete_A] at h
    rw [from_zero]
    exact congrArg State.z h
  have hk : PossibleLoss 0 2 3 7 (nb q) := ⟨p,q,x,y,h,e⟩
  have hk3 := first_full 2 2 7 (nb q) (by decide) hk
  rw [h]
  change 5 ≤ 7 ∧ ¬ 5 ≤ (run (p ++ q)).z
  omega

theorem second_diverges :
    ¬ policy (run [A,B,B,A,B]) State.z 5 ∧ policy (run [A,B,A,B,B]) State.z 5 := by
  unfold policy
  decide

end AffinityV
#print axioms AffinityV.replay
#print axioms AffinityV.from_zero
#print axioms AffinityV.append_area
#print axioms AffinityV.policy_iff
#print axioms AffinityV.bound
#print axioms AffinityV.fill
#print axioms AffinityV.delete_A
#print axioms AffinityV.cut_iff
#print axioms AffinityV.collision
#print axioms AffinityV.no_decoder
#print axioms AffinityV.persistent
#print axioms AffinityV.first_effect
#print axioms AffinityV.second_effect
#print axioms AffinityV.inherited
#print axioms AffinityV.append_counts
#print axioms AffinityV.loss_iff
#print axioms AffinityV.first_full
#print axioms AffinityV.forced_order
#print axioms AffinityV.one_error
#print axioms AffinityV.recoverable_iff
#print axioms AffinityV.first_necessary
#print axioms AffinityV.second_diverges
