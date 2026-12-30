import Std

/- ANABASIS-001. Chronological inputs. Compare rational forecasts by
   cross products, so neither normalization nor floating point is trusted. -/
namespace Anabasis

structure State where
  ones : Nat
  seen : Nat
deriving DecidableEq

def stats (xs : List Bool) : State := ⟨xs.count true, xs.length⟩

def step (s : State) (b : Bool) : State :=
  ⟨s.ones + b.toNat, s.seen + 1⟩

theorem snoc (xs : List Bool) (b : Bool) :
    stats (xs ++ [b]) = step (stats xs) b := by
  cases b <;> simp [stats, step, List.count_append]

def Same (s t : State) : Prop :=
  (s.ones + 1) * (t.seen + 2) = (t.ones + 1) * (s.seen + 2)

def Paired (s t : State) : Prop :=
  Same (step s false) (step t false) ∧ Same (step s true) (step t true)

-- The difference of the two cross products recovers the denominator.
theorem identifies (s t : State) : Paired s t ↔ s = t := by
  constructor
  · obtain ⟨a,n⟩ := s
    obtain ⟨b,m⟩ := t
    simp only [Paired, Same, step, Bool.toNat, Bool.cond_true, Bool.cond_false, Nat.add_zero]
    rintro ⟨h0,h1⟩
    rw [Nat.add_mul (a+1) 1, Nat.add_mul (b+1) 1, Nat.one_mul, Nat.one_mul] at h1
    have eq : n = m := by omega
    subst m
    have := Nat.eq_of_mul_eq_mul_right (by omega : 0 < n+1+2) h0
    have : a = b := by omega
    subst b
    rfl
  · rintro rfl
    exact ⟨rfl, rfl⟩

-- A current forecast and one successor already suffice. The 1-probe
-- has positive innovation since each state retains one pseudo-failure.
theorem one_more (s t : State) (valid : s.ones ≤ s.seen) :
    Same s t ∧ Same (step s true) (step t true) ↔ s = t := by
  constructor
  · obtain ⟨a,n⟩ := s
    obtain ⟨b,m⟩ := t
    simp only [Same, step, Bool.toNat, Bool.cond_true] at *
    rintro ⟨h,h'⟩
    rw [show m+1+2 = m+2+1 by omega, show n+1+2 = n+2+1 by omega,
        Nat.add_mul (a+1) 1, Nat.add_mul (b+1) 1, Nat.one_mul, Nat.one_mul,
        Nat.mul_add (a+1) (m+2), Nat.mul_add (b+1) (n+2),
        Nat.mul_one, Nat.mul_one] at h'
    have gap : m+2+(a+1) = n+2+(b+1) := by omega
    have eq : (n+2-(a+1)) * (m+2) = (n+2-(a+1)) * (n+2) := by
      rw [Nat.sub_mul, Nat.sub_mul, h]
      have v := congrArg (fun x => x * (n+2)) gap
      change (m+2+(a+1)) * (n+2) = (n+2+(b+1)) * (n+2) at v
      rw [Nat.add_mul (m+2) (a+1), Nat.add_mul (n+2) (b+1)] at v
      rw [Nat.mul_comm (n+2) (m+2)]
      omega
    have := Nat.eq_of_mul_eq_mul_left (by omega : 0 < n+2-(a+1)) eq
    have hn : n = m := by omega
    have ha : a = b := by omega
    rw [hn, ha]
  · rintro rfl
    exact ⟨rfl, rfl⟩

theorem all_futures (xs ys : List Bool) :
    Paired (stats xs) (stats ys) ↔
    ∀ zs, Same (stats (xs ++ zs)) (stats (ys ++ zs)) := by
  constructor
  · intro h zs
    have hs := (identifies _ _).mp h
    have hc := congrArg State.ones hs
    have hl := congrArg State.seen hs
    simp only [stats] at hc hl
    simp only [Same, stats, List.count_append, List.length_append, hc, hl]
  · intro h
    exact ⟨by simpa only [snoc] using h [false], by simpa only [snoc] using h [true]⟩

-- Streaming rational mean, stored without reduction. The next value is
-- ((seen+2) * oldMean + bit) / (seen+3).
structure Mean where
  num : Nat
  den : Nat
  ticks : Nat

def update (m : Mean) (b : Bool) : Mean :=
  ⟨m.num * (m.ticks + 2) + b.toNat * m.den, m.den * (m.ticks + 3), m.ticks + 1⟩

def Represents (m : Mean) (s : State) : Prop :=
  0 < m.den ∧ m.ticks = s.seen ∧ m.num * (s.seen + 2) = (s.ones + 1) * m.den

theorem preserves (m : Mean) (s : State) (b : Bool) (h : Represents m s) :
    Represents (update m b) (step s b) := by
  obtain ⟨hd, ht, hv⟩ := h
  simp only [Represents, step, update, ht, hv]
  refine ⟨Nat.mul_pos hd (by omega), trivial, ?_⟩
  rw [← Nat.add_mul, Nat.add_right_comm s.ones 1, Nat.mul_assoc]

def online (xs : List Bool) : Mean := xs.foldl update ⟨1,2,0⟩

theorem stream_agrees (xs : List Bool) : Represents (online xs) (stats xs) := by
  suffices h : ∀ ys : List Bool, Represents (online ys.reverse) (stats ys.reverse) by
    simpa using h xs.reverse
  intro ys
  induction ys with
  | nil => exact ⟨by decide, rfl, rfl⟩
  | cons b xs ih =>
    rw [List.reverse_cons, snoc]
    simpa only [online, List.foldl_append, List.foldl_cons, List.foldl_nil]
      using preserves (online xs.reverse) (stats xs.reverse) b ih

-- Even opposite orders need not be the same history.
theorem different_logs : ∃ xs ys, xs ≠ ys ∧ Paired (stats xs) (stats ys) := by
  exact ⟨[false,true], [true,false], by decide, (identifies _ _).mpr (by decide)⟩

theorem forecast_alias : Same (stats []) (stats [false,true]) ∧
    ¬Paired (stats []) (stats [false,true]) := by
  rw [identifies]
  exact ⟨rfl, by decide⟩

-- Last k observations suffice on every history through k. A constant
-- continuation already breaks the apparent equivalence at k+1.
def window (k : Nat) (xs : List Bool) := xs.drop (xs.length - k)

theorem finite_blind_spot (k : Nat) :
    (∀ xs : List Bool, xs.length ≤ k → window k xs = xs) ∧
    ∃ xs : List Bool, xs.length = k + 1 ∧ ¬Same (stats xs) (stats (window k xs)) := by
  constructor
  · intro xs h
    simp [window, Nat.sub_eq_zero_of_le h]
  · refine ⟨List.replicate (k+1) false, List.length_replicate, ?_⟩
    have empty (n : Nat) : (List.replicate n false).count true = 0 := by
      apply List.count_eq_zero_of_not_mem
      simp
    simp [window, Same, stats, List.drop_replicate, empty]
    omega

end Anabasis
