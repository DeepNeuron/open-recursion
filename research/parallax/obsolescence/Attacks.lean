import Relative

namespace Wisdom.Attacks

def old : Bool → Bool := id
def off : Bool → Bool := fun _ => false
def on : Bool → Bool := fun _ => true

theorem intact : Recover old old := ⟨id, fun _ => rfl⟩

theorem inversion : Recover old Bool.not := ⟨Bool.not, by intro x; cases x <;> rfl⟩

theorem collapse : ¬ Recover old off := by
  intro h
  exact Bool.noConfusion ((recover_iff old off).mp h false true rfl)

/-- A changed requirement with intact reader and an unchanged requirement
    with a collapsed reader produce exactly the same case-by-case log. -/
theorem same_failure :
    mix old off = mix off old ∧ off ≠ old ∧ Recover old old ∧ ¬ Recover old off := by
  refine ⟨?_, fun e => Bool.noConfusion (congrFun e true), intact, collapse⟩
  funext x
  cases x <;> rfl

def pair : Unit → Edges Bool := fun _ x y b => x = false ∧ y = true ∧ b = true
def keep : (Unit → Prop) → Prop := fun drop => ¬ drop ()

theorem live : Relative pair keep old := by
  refine ⟨fun _ => False, fun h => h, ?_⟩
  rintro g _ x y b ⟨rfl,rfl,rfl⟩
  rfl

/-- The log is spotless. The one report says that the reader no longer
    distinguishes these historically opposed cases. -/
theorem diagnosis : ForcedBoth old off (Relative pair keep) := by
  refine one_comparison old off ⟨false,true,by decide⟩ false true rfl _
    ⟨old,live⟩ ?_
  rintro d ⟨drop,hd,fit⟩ eq
  have bad := fit () hd false true true ⟨rfl,rfl,rfl⟩
  simp [eq] at bad

theorem reversal :
    ∃ d e, Relative pair keep d ∧ Relative pair keep e ∧
      ∀ x, current old off d x ≠ current old off e x :=
  no_action pair keep old off diagnosis.1

/-- Restoring the historical action table would introduce an error.
    The loss criterion concerns reconstructibility, not current performance. -/
theorem restoration_hurts {d} (h : Relative pair keep d) :
    signal old d = current old off d ∧ old ≠ current old off d := by
  refine ⟨?_, Ne.symm (diagnosis.2 d h).1⟩
  funext x
  simp [current,mix,off]

/-- A richer reader can split one historical class without losing it. -/
def richer : Option Bool → Option Bool := id
def coarse : Option Bool → Bool := fun x => x == some true

theorem third_symbol :
    Recover coarse richer ∧ richer none ≠ richer (some false) ∧
    coarse none = coarse (some false) :=
  ⟨⟨coarse,fun _ => rfl⟩, by decide, rfl⟩

/-- Changing only the unobserved historical requirements changes whether
    the present disagreement ever involved a transition. -/
theorem mistaken_founder :
    ∃ thenA thenB now : Bool → Bool, thenA = old ∧ thenB ≠ old ∧
      now ≠ old ∧ thenA ≠ now ∧ thenB = now := by
  have ne := same_failure.2.1
  exact ⟨old,off,off,rfl,ne,ne,Ne.symm ne,rfl⟩

end Wisdom.Attacks
