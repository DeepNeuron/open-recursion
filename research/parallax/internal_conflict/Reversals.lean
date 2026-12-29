import Std

namespace Conflict

/-- One freely varying binary provisional decision per tick. -/
inductive Walk : Nat → Bool → Bool → Nat → Prop where
  | stop (a) : Walk 0 a a 0
  | stay {d a b k} : Walk d a b k → Walk (d+1) a b k
  | flip {d a b k} : Walk d (!a) b k → Walk (d+1) a b (k+1)

def diff (a b : Bool) : Nat := if a = b then 0 else 1

theorem walk_iff (d : Nat) (a b : Bool) (k : Nat) :
    Walk d a b k ↔ k ≤ d ∧ k % 2 = diff a b := by
  constructor
  · intro path
    induction path with
    | stop => simp [diff]
    | stay _ ih => omega
    | @flip d a b k _ ih =>
      cases a <;> cases b <;> simp [diff] at * <;> omega
  · induction d generalizing a k with
    | zero =>
      rintro ⟨le,par⟩
      have z : k = 0 := by omega
      subst k
      have eq : a = b := by
        cases a <;> cases b <;> simp_all [diff]
      subst b
      exact .stop a
    | succ d ih =>
      rintro ⟨le,par⟩
      cases k with
      | zero => exact .stay (ih a 0 ⟨Nat.zero_le _,par⟩)
      | succ k =>
        apply Walk.flip
        apply ih
        cases a <;> cases b <;> simp [diff] at * <;> omega

structure Gap where
  ticks : Nat
  first : Bool
  last : Bool
  pos : 0 < ticks

def Gap.low (g : Gap) := diff g.first g.last
def Gap.high (g : Gap) := g.ticks - (g.ticks - g.low) % 2

def Lower (gs : List Gap) := (gs.map Gap.low).sum
def Upper (gs : List Gap) := (gs.map Gap.high).sum

/-- The caller supplies consecutive gaps sharing the recorded endpoints.
    No omitted samples constrain a different gap. -/
def Possible : List Gap → Nat → Prop
  | [], n => n = 0
  | g :: gs, n => ∃ k m, Walk g.ticks g.first g.last k ∧ Possible gs m ∧ n = k + m

theorem gap_shape (g : Gap) :
    g.low ≤ g.high ∧ g.low % 2 = g.high % 2 ∧ g.high ≤ g.ticks := by
  have pos := g.pos
  unfold Gap.high Gap.low diff
  split <;> omega

theorem gap_iff (g : Gap) (k : Nat) :
    Walk g.ticks g.first g.last k ↔ g.low ≤ k ∧ k ≤ g.high ∧ k % 2 = g.low % 2 := by
  rw [walk_iff]
  have pos := g.pos
  unfold Gap.high Gap.low diff
  split <;> omega

theorem bounds (gs : List Gap) :
    Lower gs ≤ Upper gs ∧ Lower gs % 2 = Upper gs % 2 := by
  induction gs with
  | nil => simp [Lower,Upper]
  | cons g gs ih =>
    have := gap_shape g
    change g.low + Lower gs ≤ g.high + Upper gs ∧
      (g.low + Lower gs) % 2 = (g.high + Upper gs) % 2
    omega

/-- No holes of the correct parity between the two endpoints. -/
theorem reversal_set (gs : List Gap) (n : Nat) :
    Possible gs n ↔ Lower gs ≤ n ∧ n ≤ Upper gs ∧ n % 2 = Lower gs % 2 := by
  induction gs generalizing n with
  | nil => simp [Lower,Upper,Possible]; omega
  | cons g gs ih =>
    change Possible (g :: gs) n ↔
      g.low + Lower gs ≤ n ∧ n ≤ g.high + Upper gs ∧ n % 2 = (g.low + Lower gs) % 2
    rw [Possible]
    have := gap_shape g
    have rest := bounds gs
    constructor
    · rintro ⟨k,m,w,ms,eq⟩
      have hk := (gap_iff g k).mp w
      have hm := (ih m).mp ms
      omega
    · intro hn
      by_cases enough : n ≤ g.high + Lower gs
      · refine ⟨n - Lower gs,Lower gs,(gap_iff _ _).mpr ?_,(ih _).mpr ?_,?_⟩ <;> omega
      · refine ⟨g.high,n - g.high,(gap_iff _ _).mpr ?_,(ih _).mpr ?_,?_⟩ <;> omega

end Conflict
