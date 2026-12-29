import Mechanism

namespace Cause
variable {C G P : Type}

/-- A probe measures one change bit in one context. The map to a sharing
    block is a substantive invariance assumption made before measurement. -/
def Fits (group : C → G) (seen : C → P → Prop) (target : G → P → Bool)
    (h : G → P → Bool) :=
  ∀ c p, seen c p → h (group c) p = target (group c) p

def Covers (group : C → G) (seen : C → P → Prop) (c : C) (p : P) :=
  ∃ d, seen d p ∧ group d = group c

/-- An unobserved group/probe coordinate has an explicit one-bit rival. -/
theorem transport (group : C → G) (seen : C → P → Prop)
    (target : G → P → Bool) (c : C) (p : P) :
    (∀ h, Fits group seen target h → h (group c) p = target (group c) p) ↔
    Covers group seen c p := by
  classical
  constructor
  · intro forces
    apply Classical.byContradiction
    intro missing
    let alt := fun g q => if g = group c ∧ q = p then !(target g q) else target g q
    have fit : Fits group seen target alt := by
      intro d q dq
      have ne : ¬ (group d = group c ∧ q = p) := by
        rintro ⟨eq,rfl⟩
        exact missing ⟨d,dq,eq⟩
      simp [alt,ne]
    have bad := forces alt fit
    simp [alt] at bad
  · rintro ⟨d,obs,eq⟩ h fit
    rw [← eq]
    exact fit d p obs

theorem complete_iff (group : C → G) (seen : C → P → Prop)
    (target : G → P → Bool) :
    (∀ h, Fits group seen target h → ∀ c p, h (group c) p = target (group c) p)
    ↔ ∀ c p, Covers group seen c p := by
  constructor
  · exact fun all c p => (transport group seen target c p).mp (fun h ok => all h ok c p)
  · exact fun cover h ok c p => (transport group seen target c p).mpr (cover c p) h ok

/-- Sharing has a testable implication even though finite agreement
    does not prove the absence of future drift. -/
theorem refute_sharing (group : C → G) (log : C → P → Bool)
    (seen : C → P → Prop) (c d : C) (p : P) (same : group c = group d)
    (hc : seen c p) (hd : seen d p) (neq : log c p ≠ log d p) :
    ¬ ∃ h : G → P → Bool, ∀ i j, seen i j → log i j = h (group i) j := by
  rintro ⟨h,fit⟩
  exact neq (by rw [fit c p hc, fit d p hd, same])

/-- Does a reason matter at this backup setting? Both sides of the
    contrast have to be covered. They may come from different scenarios. -/
theorem contrast (group : C → G) (seen : C → Bool × Bool → Prop)
    (target : G → Bool × Bool → Bool) (c : C) (b : Bool) :
    (∀ h, Fits group seen target h →
      (h (group c) (false,b) ≠ h (group c) (true,b) ↔
       target (group c) (false,b) ≠ target (group c) (true,b))) ↔
    Covers group seen c (false,b) ∧ Covers group seen c (true,b) := by
  classical
  constructor
  · intro determined
    have need (r : Bool) : Covers group seen c (r,b) := by
      apply Classical.byContradiction
      intro miss
      let alt := fun g q =>
        if g = group c ∧ q = (r,b) then !(target g q) else target g q
      have ok : Fits group seen target alt := by
        intro d q dq
        have ne : ¬ (group d = group c ∧ q = (r,b)) := by
          rintro ⟨eq,rfl⟩
          exact miss ⟨d,dq,eq⟩
        simp [alt,ne]
      have bad := determined alt ok
      cases r <;> cases u : target (group c) (false,b) <;>
        cases v : target (group c) (true,b) <;> simp [alt,u,v] at bad
    exact ⟨need false,need true⟩
  · rintro ⟨lo,hi⟩ h ok
    rw [(transport group seen target c _).mpr lo h ok,
        (transport group seen target c _).mpr hi h ok]

end Cause
