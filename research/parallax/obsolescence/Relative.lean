import Comparisons

namespace Wisdom

variable {X G : Type} (reports : G → Edges X) (budget : (G → Prop) → Prop)

/-- Pair comparisons only. The same dropped sources apply to every pair. -/
def Relative (d : X → Bool) : Prop :=
  ∃ drop, budget drop ∧ ∀ g, ¬ drop g → ∀ x y b, reports g x y b → (d x ^^ d y) = b

def Refuted (d : X → Bool) : Prop :=
  ∀ drop, budget drop → ∃ g, ¬ drop g ∧ ∃ x y b, reports g x y b ∧ (d x ^^ d y) ≠ b

theorem refuted_iff (d : X → Bool) :
    Refuted reports budget d ↔ ¬ Relative reports budget d := by
  constructor
  · rintro ref ⟨drop, hd, fit⟩
    obtain ⟨g, hg, x, y, b, h, bad⟩ := ref drop hd
    exact bad (fit g hg x y b h)
  · intro no drop hd
    apply Classical.byContradiction
    intro none
    exact no ⟨drop, hd, fun g hg x y b h =>
      Classical.byContradiction fun bad => none ⟨g,hg,x,y,b,h,bad⟩⟩

theorem mirror {d : X → Bool} (h : Relative reports budget d) :
    Relative reports budget (fun x => !d x) := by
  obtain ⟨drop,hd,fit⟩ := h
  refine ⟨drop,hd,fun g hg x y b e => ?_⟩
  rw [← fit g hg x y b e]
  dsimp only
  cases d x <;> cases d y <;> rfl

/-- Two kinds of disagreement must survive every permitted deletion.
    The same report may witness both. -/
theorem two_exclusions (old log : X → Bool) (h : Varied old) :
    ForcedBoth old log (Relative reports budget) ↔
      (∃ d, Relative reports budget d) ∧ Refuted reports budget log ∧
      Refuted reports budget (fun _ => false) := by
  rw [three_exclusions old log _ h, refuted_iff, refuted_iff]
  constructor
  · exact fun ⟨live,hm,hf,_⟩ => ⟨live,hm,hf⟩
  · exact fun ⟨live,hm,hf⟩ => ⟨live,hm,hf,fun t => hf (mirror reports budget t)⟩

/-- There are two admissible histories reversing every present action at
    once. Even perfect knowledge of the joint diagnosis need not prescribe. -/
theorem no_action (old log : X → Bool) (live : ∃ d, Relative reports budget d) :
    ∃ d e, Relative reports budget d ∧ Relative reports budget e ∧
      ∀ x, current old log d x ≠ current old log e x := by
  obtain ⟨d, hd⟩ := live
  refine ⟨d, _, hd, mirror reports budget hd, fun x => ?_⟩
  unfold current signal mix
  dsimp only
  cases old x <;> cases d x <;> cases log x <;> decide

/-- If the mismatch log gives the same bit on two cases, opposite
    deviations there simultaneously rule out both constant words and the log. -/
theorem one_comparison (old log : X → Bool) (varied : Varied old)
    (i j : X) (eq : log i = log j) (possible : (X → Bool) → Prop)
    (live : ∃ d, possible d) (diff : ∀ d, possible d → d i ≠ d j) :
    ForcedBoth old log possible := by
  apply (three_exclusions old log possible varied).mpr
  exact ⟨live,fun h => diff _ h eq,fun h => diff _ h rfl,fun h => diff _ h rfl⟩

end Wisdom
