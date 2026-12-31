import Adaptive

namespace Becoming

inductive Role where
  | direct | follower | common
  deriving DecidableEq
open Role

-- A disconnected follower returns to the common cue. Only the local
-- command is varied, holding that cue and every other drive fixed.
def output (role : Role) (cue admits alt connected : Bool) : Bool :=
  let drive := if admits && alt then !cue else cue
  match role with
  | direct => drive
  | follower => if connected then drive else cue
  | common => cue

def contrast (role : Role) (cue admits connected : Bool) : Bool :=
  output role cue admits false connected != output role cue admits true connected

def reference (role : Role) (cue : Bool) :=
  (contrast role cue true true, contrast role cue true false)

theorem passive : ∀ r c a k, output r c a false k = c := by
  intro r c a k
  cases r <;> cases a <;> cases k <;> rfl

theorem linkedTie (cue admits alt : Bool) :
    output direct cue admits alt true = output follower cue admits alt true := rfl

theorem roles (c : Bool) :
    reference direct c = (true,true) ∧ reference follower c = (true,false) ∧
    reference common c = (false,false) := by
  cases c <;> decide

theorem identifyRole (r t : Role) (a b : Bool) :
    reference r a = reference t b ↔ r = t := by
  cases r <;> cases t <;> cases a <;> cases b <;> decide

theorem linkedProfile (s : Source) (q : Load) (c : Bool) :
    contrast direct c (reacts s q) true = reacts s q ∧
    contrast follower c (reacts s q) true = reacts s q := by
  cases reacts s q <;> cases c <;> decide

theorem distinct : ∀ s t : Source, (∀ q, reacts s q = reacts t q) → s = t := by decide

-- Matching role and all connected contrasts identifies a causal slot,
-- independently of the cue and the observer's chosen display order.
theorem matchSlot {s t : Source} {r u : Role} {a b : Bool}
    (influenced : r ≠ common)
    (ref : reference r a = reference u b)
    (same : ∀ q, contrast r a (reacts s q) true = contrast u b (reacts t q) true) :
    r = u ∧ s = t := by
  obtain rfl := (identifyRole r u a b).mp ref
  refine ⟨rfl,distinct s t ?_⟩
  intro q
  cases r with
  | common => contradiction
  | direct => simpa only [(linkedProfile s q a).1, (linkedProfile t q b).1] using same q
  | follower => simpa only [(linkedProfile s q a).2, (linkedProfile t q b).2] using same q

-- The archive records every mechanism, with no mark for which one
-- the current operator once controlled. The reader may use the whole
-- present response function, which subsumes any adaptive sequence.
structure World where
  past : Source
  now : Source

def evidence {A : Type} (archive : A) (w : World) :=
  (archive, reacts w.now)

def possible {A : Type} (archive : A) (w : World) (allowed : World → Prop)
    (s : Source) :=
  ∃ v, allowed v ∧ evidence archive v = evidence archive w ∧ v.past = s

theorem continuous {A : Type} (archive : A) (w : World) (s : Source) :
    possible archive w (fun v => v.past = v.now) s ↔ s = w.now := by
  constructor
  · rintro ⟨v,h,obs,rfl⟩
    rw [h]
    exact distinct _ _ (congrFun (congrArg Prod.snd obs))
  · intro h
    exact ⟨⟨s,w.now⟩,h,rfl,rfl⟩

theorem reassigned {A : Type} (archive : A) (w : World) (s : Source) :
    possible archive w (fun _ => True) s :=
  ⟨⟨s,w.now⟩,trivial,rfl,rfl⟩

theorem noReader {A : Type} (archive : A)
    (read : (A × (Load → Bool)) → Source) :
    ¬ ∀ w, read (evidence archive w) = w.past := by
  intro h
  have bad : (0 : Source) = 1 := (h ⟨0,0⟩).symm.trans (h ⟨1,0⟩)
  exact (by decide : (0 : Source) ≠ 1) bad

-- Even if the same actuator persists, indistinguishable mechanical
-- responses make a universal source decoder impossible.
theorem twins {S O : Type} (profile : S → O) (s t : S) (ne : s ≠ t)
    (copy : profile s = profile t) (read : O → S) :
    ¬ ∀ x, read (profile x) = x := by
  intro h
  exact ne ((h s).symm.trans ((congrArg read copy).trans (h t)))

end Becoming
