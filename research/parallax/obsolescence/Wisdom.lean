import Std

namespace Wisdom

variable {X S : Type}

/-- A single relabelling must work across the entire case set. -/
def Recover (old : X → Bool) (read : X → S) : Prop :=
  ∃ key : S → Bool, ∀ x, key (read x) = old x

theorem recover_iff (old : X → Bool) (read : X → S) :
    Recover old read ↔ ∀ x y, read x = read y → old x = old y := by
  constructor
  · rintro ⟨key, h⟩ x y eq
    rw [← h x, ← h y, eq]
  · intro consistent
    classical
    let key := fun s => decide (∃ x, read x = s ∧ old x = true)
    refine ⟨key, fun x => ?_⟩
    cases e : old x with
    | false =>
      have no : ¬ ∃ y, read y = read x ∧ old y = true := by
        rintro ⟨y, eq, hy⟩
        exact Bool.noConfusion (hy.symm.trans ((consistent y x eq).trans e))
      simp [key, no]
    | true => exact decide_eq_true (show ∃ y, read y = read x ∧ old y = true from ⟨x,rfl,e⟩)

def mix (f g : X → Bool) : X → Bool := fun x => f x ^^ g x

def Flat (f : X → Bool) := ∃ b, ∀ x, f x = b

def Varied (old : X → Bool) := ∃ x y, old x ≠ old y

/-- For binary signals and both historical actions in use, loss is
    exactly nonconstant deviation. This need not hold for a richer signal. -/
theorem binary (old read : X → Bool) (h : Varied old) :
    Recover old read ↔ Flat (mix old read) := by
  constructor
  · rintro ⟨key, ok⟩
    have diff : key false ≠ key true := by
      intro same
      have constant : ∀ x, old x = key true := by
        intro x
        rw [← ok x]
        cases read x
        · exact same
        · rfl
      obtain ⟨x,y,ne⟩ := h
      exact ne ((constant x).trans (constant y).symm)
    refine ⟨key false, fun x => ?_⟩
    unfold mix
    rw [← ok x]
    cases read x <;> cases e : key false <;> cases f : key true <;> simp_all
  · rintro ⟨b, hb⟩
    refine ⟨fun v => b ^^ v, fun x => ?_⟩
    rw [← hb x]
    simp [mix]

/-- Given only the mismatch log and founding rule, a candidate deviation
    supplies both missing tables. -/
def signal (old d : X → Bool) := mix old d
def current (old log d : X → Bool) := mix (signal old d) log

theorem reconstruct (old read required : X → Bool) :
    signal old (mix old read) = read ∧
    current old (mix read required) (mix old read) = required := by
  constructor <;> funext x <;> simp [signal, current, mix, Bool.xor_assoc]

theorem roundtrip (old log d : X → Bool) :
    mix old (signal old d) = d ∧ mix (signal old d) (current old log d) = log := by
  constructor
  · funext x; simp [signal, mix]
  · funext x; unfold current mix; simp

theorem unchanged (old log d : X → Bool) :
    current old log d = old ↔ d = log := by
  constructor
  · intro h
    funext x
    have eq := congrFun h x
    unfold current signal mix at eq
    cases e : old x <;> cases f : d x <;> cases g : log x <;> simp_all
  · rintro rfl
    funext x
    simp [current, signal, mix]

def Both (old log d : X → Bool) : Prop :=
  current old log d ≠ old ∧ ¬ Recover old (signal old d)

def ForcedBoth (old log : X → Bool) (possible : (X → Bool) → Prop) :=
  (∃ d, possible d) ∧ ∀ d, possible d → Both old log d

/-- The three alternatives may coincide. Inconsistent evidence forces nothing. -/
theorem three_exclusions (old log : X → Bool) (possible : (X → Bool) → Prop)
    (h : Varied old) :
    ForcedBoth old log possible ↔ (∃ d, possible d) ∧
      ¬ possible log ∧ ¬ possible (fun _ => false) ∧ ¬ possible (fun _ => true) := by
  have iffBoth : ∀ d, Both old log d ↔ d ≠ log ∧ ¬ Flat d := by
    intro d
    unfold Both
    rw [ne_eq, unchanged, binary old _ h, (roundtrip old log d).1]
  constructor
  · rintro ⟨live, all⟩
    refine ⟨live, fun f => ((iffBoth _).mp (all _ f)).1 rfl, ?_, ?_⟩
    · exact fun f => ((iffBoth _).mp (all _ f)).2 ⟨false, fun _ => rfl⟩
    · exact fun f => ((iffBoth _).mp (all _ f)).2 ⟨true, fun _ => rfl⟩
  · rintro ⟨live, noLog, noFalse, noTrue⟩
    refine ⟨live, fun d hd => (iffBoth d).mpr ⟨?_, ?_⟩⟩
    · exact fun eq => noLog (eq ▸ hd)
    · rintro ⟨b,hb⟩
      have same : d = fun _ => b := funext hb
      rw [same] at hd
      cases b
      · exact noFalse hd
      · exact noTrue hd

end Wisdom
