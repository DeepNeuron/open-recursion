import Std

namespace Conflict

/-- Four counts in a paired binary population. First bit is control.
    n units, a and b positive outcomes, k different decisions. -/
def Joint (n a b k : Nat) : Prop :=
  ∃ no up down yes : Nat, n = no + up + down + yes ∧
    a = down + yes ∧ b = up + yes ∧ k = up + down

def least (a b : Nat) := a - b + (b - a)
def most (n a b : Nat) := min (a+b) (2*n - (a+b))

/-- Opposite signed changes can cancel. The parity restriction is essential. -/
theorem pairing (n a b k : Nat) (ha : a ≤ n) (hb : b ≤ n) :
    Joint n a b k ↔
      least a b ≤ k ∧ k ≤ most n a b ∧ k % 2 = (a+b) % 2 := by
  unfold least most
  constructor
  · rintro ⟨no,up,down,yes,hn,hc,ht,hk⟩
    omega
  · rintro ⟨lo,hi,par⟩
    let yes := (a+b-k)/2
    refine ⟨n-(k+yes),b-yes,a-yes,yes,?_⟩
    unfold yes
    omega

theorem equal_margins (m : Nat) :
    Joint (2*m) m m 0 ∧ Joint (2*m) m m (2*m) :=
  ⟨⟨m,0,0,m,by omega⟩,⟨0,m,m,0,by omega⟩⟩

/-- When directional switches cannot cancel, rate change counts all changes. -/
theorem directional (up down : Nat) :
    up + down = least up down ↔ up = 0 ∨ down = 0 := by
  unfold least
  omega

end Conflict
