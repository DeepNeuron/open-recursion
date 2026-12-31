import Model
namespace Sovereignty

/-! Lower bounds for every adaptive finite binary decision tree.
After one write there are two live worlds. The successful one retains
a delivery fault that the failed one has spent. This asymmetry matters. -/

def cost (d r : Nat) := if d = 0 then 1 else 2*(d+r)+1

/-- Three simultaneous invariants, respectively before the first write,
after a write of unknown outcome, and after the first negative reading
when just one delivery failure was available. -/
theorem adversary (p : Plan) :
    (∀ d r, safe p false d r → cost d r ≤ depth p) ∧
    (∀ d r, safe p true (d+1) r → safe p false d r → 2*(d+r)+2 ≤ depth p) ∧
    (∀ r, safe p true 1 r → safe p false 0 (r+1) → 2*r+3 ≤ depth p) := by
  induction p with
  | stop =>
    simp [safe]
  | issue p ih =>
    rw [depth]
    refine ⟨?_,?_,?_⟩
    · intro d r h
      rw [safe] at h
      cases d with
      | zero => simp [cost]
      | succ d =>
        have m := ih.2.1 d r h.1 (h.2 (by omega))
        simp only [cost,Nat.succ_ne_zero,↓reduceIte]
        omega
    · intro d r h _
      rw [safe] at h
      have := ih.2.1 d r h.1 (h.2 (by omega))
      omega
    · intro r h _
      rw [safe] at h
      have := ih.2.1 0 r h.1 (h.2 (by decide))
      omega
  | read y n iy ino =>
    rw [depth]
    refine ⟨?_,?_,?_⟩
    · intro d r h
      rw [safe] at h
      have := ino.1 d r h.1
      omega
    · intro d r h b
      simp only [safe] at h b
      cases d with
      | succ d =>
        have := ino.1 (d+1) r b.1
        simp only [cost,Nat.succ_ne_zero,↓reduceIte] at this
        omega
      | zero =>
        cases r with
        | zero =>
          have := positive _ _ _ b.1
          omega
        | succ r =>
          have := ino.2.2 r (h.2 (by omega)) b.1
          omega
    · intro r h b
      simp only [safe] at h b
      have := iy.2.1 0 r h.1 (b.2 (by omega))
      omega

theorem lower (p : Plan) (d r : Nat) (h : solves p d r) :
    cost d r ≤ depth p := (adversary p).1 d r h

def scarceCost (d r : Nat) := if d = 0 then 1 else d*(r+2)+r+1

/-- With only d writes left, an extra write is impossible as long as
the first world can still have d delivery failures in reserve. Follow
truthful negatives in the second world until this ambiguity is gone. -/
theorem hold (p : Plan) (d r s : Nat) (good : safe p true (d+1) s)
    (bad : safe p false d r) (cap : writes p ≤ d+1) :
    ∃ q, safe q false d r ∧ writes q ≤ d+1 ∧ depth q + s + 1 ≤ depth p := by
  induction p generalizing s with
  | stop => contradiction
  | issue p _ =>
    rw [safe] at good
    rw [writes] at cap
    have h := writes_needed _ _ _ (good.2 (by omega))
    omega
  | read y n _ ih =>
    simp only [safe] at good bad
    rw [writes] at cap
    rw [depth]
    cases s with
    | zero => exact ⟨n,bad.1,by omega,by omega⟩
    | succ s =>
      obtain ⟨q,h,c,k⟩ := ih s (good.2 (by omega)) bad.1 (by omega)
      exact ⟨q,h,c,by omega⟩

/-- Induct on the delivery budget. Strip any initial reads, which
admit truthful negatives and give no evidence about the next write. -/
theorem first_write (p : Plan) (d r : Nat) (h : solves p d r) :
    ∃ q, solves (.issue q) d r ∧ writes (.issue q) ≤ writes p ∧
      depth (.issue q) ≤ depth p := by
  unfold solves at *
  induction p with
  | stop => contradiction
  | issue p _ => exact ⟨p,h,Nat.le_refl _,Nat.le_refl _⟩
  | read y n _ ih =>
    rw [safe] at h
    obtain ⟨q,ok,w,k⟩ := ih h.1
    rw [writes,depth]
    exact ⟨q,ok,by omega,by omega⟩

theorem scarce_lower (p : Plan) (d r : Nat) (h : solves p d r)
    (cap : writes p ≤ d+1) : scarceCost d r ≤ depth p := by
  induction d generalizing p with
  | zero => exact positive _ _ _ h
  | succ d ih =>
    cases d with
    | zero =>
      have := lower _ _ _ h
      simp [scarceCost,cost] at *
      omega
    | succ d =>
      obtain ⟨q,ok,w,k⟩ := first_write p _ _ h
      rw [solves,safe] at ok
      rw [writes] at w
      rw [depth] at k
      obtain ⟨a,b,c,t⟩ := hold q (d+1) r r ok.1 (ok.2 (by omega)) (by omega)
      have u := ih a b c
      simp only [scarceCost,Nat.succ_ne_zero,↓reduceIte,Nat.succ_mul] at u ⊢
      omega

end Sovereignty
