import Diameter

/-! Two kinds of edge. The first carries a measured log contrast.
The second represents the claim that a device has nominal gain.
Those claims are fixed at zero, even when an explanation rejects them. -/
namespace Grounding

structure Rig (V E : Type) where
  left : E → V
  right : E → V
  radius : E → Nat
  ref : V → V
  stable : ∀ i, ref (ref i) = ref i
  allowed : (E ⊕ V → Prop) → Prop

variable {V E : Type} (R : Rig V E)

def Rig.network : Network V (E ⊕ V) where
  left := Sum.elim R.left id
  right := Sum.elim R.right R.ref
  radius := Sum.elim R.radius (fun _ => 0)
  allowed := R.allowed

def recordOf (y : E → Int) : E ⊕ V → Int := Sum.elim y (fun _ => 0)

def grounded (u v : V) (width : Nat) :=
  ∀ y x z a b, fits R.network (recordOf y) x a → fits R.network (recordOf y) z b →
    (x v - x u) - (z v - z u) ≤ (width : Int)

variable {R} {u v : V} {a b : E ⊕ V → Prop}

/-- The ordinary obstruction may give nonzero observations on reference
edges that only one world accepts. Translate both potentials by the same
vertex-dependent center to make every required reference reading zero. -/
theorem centered {k : Nat} (ha : R.allowed a) (hb : R.allowed b)
    (miss : ¬ Path R.network a b u v k) :
    ∃ y x z, fits R.network (recordOf y) x a ∧ fits R.network (recordOf y) z b ∧
      (x v - x u) - (z v - z u) = 2*((k : Int)+1) := by
  classical
  obtain ⟨w,wu,wv,lipschitz⟩ := potential miss
  let c := fun i => if a (.inr i) then w i - w (R.ref i) else w (R.ref i) - w i
  have fixed (i : V) : c (R.ref i) = 0 := by simp [c,R.stable]
  let x := fun i => c i + w i
  let z := fun i => c i - w i
  let y := fun e => if a (.inl e) then z (R.left e) - z (R.right e)
    else if b (.inl e) then x (R.left e) - x (R.right e) else c (R.left e) - c (R.right e)
  refine ⟨y,x,z,⟨ha,?_⟩,⟨hb,?_⟩,?_⟩
  · intro e ea
    cases e with
    | inl e =>
      change ¬a (.inl e) at ea
      by_cases eb : b (.inl e)
      · simp [reading,Rig.network,recordOf,y,ea,eb] <;> omega
      · have h := lipschitz (.inl e) ⟨ea,eb⟩
        simp [reading,Rig.network,recordOf,y,ea,eb,x] at *
        omega
    | inr i =>
      have hc : c i = w (R.ref i) - w i := if_neg ea
      simp [reading,Rig.network,recordOf,x,fixed,hc]
      <;> omega
  · intro e eb
    cases e with
    | inl e =>
      by_cases ea : a (.inl e)
      · simp [reading,Rig.network,recordOf,y,ea] <;> omega
      · have h := lipschitz (.inl e) ⟨ea,eb⟩
        simp [reading,Rig.network,recordOf,y,ea,eb,z] at *
        omega
    | inr i =>
      by_cases ea : a (.inr i)
      · have hc : c i = w i - w (R.ref i) := if_pos ea
        simp [reading,Rig.network,recordOf,z,fixed,hc] <;> omega
      · have h := lipschitz (.inr i) ⟨ea,eb⟩
        have hc : c i = w (R.ref i) - w i := if_neg ea
        simp [reading,Rig.network,recordOf,z,fixed,hc] at h ⊢
        omega
  · dsimp only [x,z]
    omega

/-- Exact criterion even with fixed-zero reference observations. -/
theorem grounding_iff (R : Rig V E) (u v : V) (width : Nat) :
    grounded R u v width ↔ robust R.network u v (width / 2) := by
  constructor
  · intro bound a b ha hb
    apply Classical.byContradiction
    intro miss
    obtain ⟨obs,p,q,hp,hq,gap⟩ := centered ha hb miss
    have := bound obs p q a b hp hq
    omega
  · intro h obs p q c d hp hq
    exact (diameter_iff _ _ _ _).mpr h (recordOf obs) p q c d hp hq

end Grounding
#print axioms Grounding.grounding_iff
