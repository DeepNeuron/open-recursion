import Std

namespace Cave.Echo

/-- Every echo experiment returns delay modulo a positive pulse period.
The prisoner can choose the next period from the observations so far. -/
inductive Plan where
  | finish (claim : Nat)
  | pulse (period : Nat) (positive : 0 < period) (next : Nat → Plan)

def result (delay : Nat) : Plan → Nat
  | .finish c => c
  | .pulse p _ k => result delay (k (delay % p))

/-- A positive stride preserves the entire realized path. Its value is
constructed from the periods actually selected along that path. -/
theorem aliases (p : Plan) (d : Nat) :
    ∃ m > 0, ∀ k, result (d+k*m) p = result d p := by
  induction p with
  | finish c => exact ⟨1,by decide,fun _ => rfl⟩
  | pulse n pos next ih =>
    obtain ⟨m,hm,same⟩ := ih (d%n)
    refine ⟨m*n,Nat.mul_pos hm pos,?_⟩
    intro k
    have phase : (d+k*(m*n)) % n = d%n := by
      rw [← Nat.mul_assoc,Nat.add_mul_mod_self_right]
    rw [result,result,phase]
    simpa [Nat.mul_left_comm,Nat.mul_assoc,Nat.mul_comm] using same (k*n)

theorem no_delay_bound (p : Plan) (d : Nat) :
    ∃ actual, result actual p = result d p ∧ result actual p < actual := by
  obtain ⟨m,pos,h⟩ := aliases p d
  refine ⟨d+(result d p+1)*m,h _,?_⟩
  rw [h]
  have := Nat.mul_le_mul_left (result d p+1) pos
  omega

/-- A second period excludes delay 16 but still permits 64, 104, ... -/
theorem two_periods (d : Nat) :
    d % 8 = 0 ∧ d % 5 = 4 ↔ ∃ k : Nat, d = 24 + 40*k := by
  constructor
  · intro h
    exact ⟨d/40,by omega⟩
  · rintro ⟨k,rfl⟩
    omega

end Cave.Echo
#print axioms Cave.Echo.no_delay_bound
#print axioms Cave.Echo.two_periods
