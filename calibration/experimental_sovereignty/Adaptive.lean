import Lower
namespace Sovereignty

/-- k counts remaining positives needed to rule out a failed write.
g is the excess of positives over negatives since the last write.
A negative at g=0 pays for a retry. Fuel bounds all branches. -/
def loop : Nat → Nat → Nat → Plan
  | 0, _, _ => .stop
  | _+1, 0, _ => .stop
  | n+1, k+1, 0 =>
      .read (loop n k 1) (.issue (loop (n-1) k 0))
  | n+1, k+1, g+1 =>
      .read (loop n k (g+2)) (loop n (k+1) g)
termination_by n _ _ => n

def allowed (state : Bool) (d r k g : Nat) : Prop :=
  if state then d+r ≤ k+g else d+r < k

theorem loop_ok (n k g : Nat) (fuel : 2*k+g ≤ n) :
    depth (loop n k g) ≤ n ∧
    ∀ x d r, allowed x d r k g → safe (loop n k g) x d r := by
  induction n using Nat.strongRecOn generalizing k g with
  | ind n ih =>
    cases n with
    | zero =>
      rw [loop]
      refine ⟨Nat.le_refl _,?_⟩
      intro x d r h
      cases x <;> simp [allowed,safe] at * <;> omega
    | succ n =>
      cases k with
      | zero =>
        rw [loop]
        refine ⟨Nat.zero_le _,?_⟩
        intro x d r h
        cases x <;> simp [allowed,safe] at *
      | succ k =>
        cases g with
        | zero =>
          obtain ⟨dy,y⟩ := ih n (by omega) k 1 (by omega)
          obtain ⟨dn,no⟩ := ih (n-1) (by omega) k 0 (by omega)
          rw [loop]
          constructor
          · rw [depth,depth]; omega
          intro x d r h
          cases x <;> simp only [allowed, Bool.false_eq_true,↓reduceIte] at h
          · rw [safe,safe]
            refine ⟨⟨no true d r ?_,fun e => no false _ _ ?_⟩,fun e => y false _ _ ?_⟩ <;>
              simp [allowed] <;> omega
          · rw [safe]
            refine ⟨y true _ _ ?_,?_⟩
            · simp [allowed]; omega
            intro e
            rw [safe]
            refine ⟨no true _ _ ?_,fun f => no false _ _ ?_⟩ <;>
              simp [allowed] <;> omega
        | succ g =>
          obtain ⟨dy,y⟩ := ih n (by omega) k (g+2) (by omega)
          obtain ⟨dn,no⟩ := ih n (by omega) (k+1) g (by omega)
          rw [loop]
          constructor
          · rw [depth]; omega
          intro x d r h
          cases x <;> simp only [allowed, Bool.false_eq_true,↓reduceIte] at h
          · rw [safe]
            exact ⟨no false _ _ (by simp [allowed]; omega),
              fun _ => y false _ _ (by simp [allowed]; omega)⟩
          · rw [safe]
            exact ⟨y true _ _ (by simp [allowed]; omega),
              fun _ => no true _ _ (by simp [allowed]; omega)⟩

def fast (d r : Nat) : Plan :=
  if d = 0 then .issue .stop else .issue (loop (2*(d+r)) (d+r) 0)

theorem optimum (d r : Nat) :
    solves (fast d r) d r ∧ depth (fast d r) = cost d r ∧
    ∀ p, solves p d r → cost d r ≤ depth p := by
  obtain ⟨size,h⟩ := loop_ok (2*(d+r)) (d+r) 0 (by omega)
  have ok : solves (fast d r) d r := by
    unfold fast solves
    split
    · simp_all [safe]
    rw [safe]
    exact ⟨h true d r (by simp [allowed]),fun _ => h false _ _ (by simp [allowed]; omega)⟩
  refine ⟨ok,Nat.le_antisymm ?_ (lower _ _ _ ok),fun p => lower p d r⟩
  unfold fast cost
  split <;> simp only [depth] <;> omega

end Sovereignty
#print axioms Sovereignty.optimum
