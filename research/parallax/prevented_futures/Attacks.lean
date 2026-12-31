import Replay

namespace Prevention.Attacks

/-- Both sources can be honest. Group 0 reports failure at (0,1) and
    reconstructs (1,1). Group 1 reports failure at (1,0). -/
def storm : Archive Load Nat := decode [2,4,0,0,0,1]

theorem intact : Joint productOrder storm 0 true := by
  exact (joint_iff ..).mpr ⟨[], by decide, by decide⟩

theorem one_source : Forced productOrder storm 1 true := by
  refine ⟨(joint_iff ..).mpr ⟨[], by decide, by decide⟩, ?_⟩
  rw [joint_iff]
  rintro ⟨d, hd, possible⟩
  cases d with
  | nil => revert possible; decide
  | cons g rest =>
    have e : rest = [] := by simpa using hd
    subst rest
    by_cases h : g = 0
    · subst g; revert possible; decide
    by_cases j : g = 1
    · subst g; revert possible; decide
    have k : check productOrder storm [g] [g] (!true) = false := by
      have rewriteStorm : storm =
          ⟨(0,0), [(1,1),(2,0)], [(0,(0,1),true),(1,(1,0),true)], [(0,(1,1))]⟩ := by
        rfl
      rw [rewriteStorm]
      simp [check, records, retained, agrees, h, j, Ne.symm h, Ne.symm j,
        compatible, productOrder, List.contains_iff]
    exact Bool.noConfusion (k.symm.trans possible)

theorem split_can_deny : Split productOrder storm 1 false :=
  ⟨[1], [0], by decide, by decide, (check_exact ..).mp (by decide)⟩

theorem factor_two_attained :
    ¬ Joint productOrder storm 1 false ∧ Joint productOrder storm 2 false :=
  ⟨one_source.2, combine productOrder storm split_can_deny⟩

theorem no_evidence :
    Joint productOrder (decode [0,0,0,0,0,0]) 0 true ∧
    Joint productOrder (decode [0,0,0,0,0,0]) 0 false :=
  ⟨(joint_iff ..).mpr ⟨[], by decide, by decide⟩,
   (joint_iff ..).mpr ⟨[], by decide, by decide⟩⟩

/-- Only the vulnerability of the named town changes between models.
    One of two towns floods without protection. Both survive with it. -/
def flood (vulnerable town protectedByGate : Bool) :=
  (town == vulnerable) && !protectedByGate

def count (vulnerable action : Bool) :=
  (flood vulnerable false action).toNat + (flood vulnerable true action).toNat

theorem equal_rates :
    (∀ action, count true action = count false action) ∧
    (∀ town, flood true town true = flood false town true) ∧
    flood true true false ≠ flood false true false := by decide

/-- Removing the gate while leaving a fallback policy active differs from
    disabling both. An idle backup can be decisive in the comparison. -/
def damage (gate automatic : Bool) :=
  let backup := automatic && !gate
  !gate && !backup

theorem standby :
    damage true true = damage true false ∧
    damage false true = false ∧ damage false false = true := by decide

/-- Completion at day two instead of day one is prevention only by day one. -/
def byDay (gate : Bool) (day : Nat) := decide ((if gate then 2 else 1) ≤ day)

theorem delay :
    byDay true 1 = false ∧ byDay false 1 = true ∧
    byDay true 2 = true ∧ byDay false 2 = true := by decide

/-- If local and analogue responses may differ, even equal loads need not
    carry the same outcome. Both responses are monotone and safe at zero. -/
theorem transport :
    (∃ f : Nat → Prop, (∀ i j, i ≤ j → f i → f j) ∧ ¬ f 0 ∧ f 1) ∧
    (∃ g : Nat → Prop, (∀ i j, i ≤ j → g i → g j) ∧ ¬ g 0 ∧ ¬ g 1) :=
  ⟨⟨fun i => 1 ≤ i, fun _ _ h t => Nat.le_trans t h, by decide, by decide⟩,
   ⟨fun _ => False, fun _ _ _ t => t, id, id⟩⟩

end Prevention.Attacks
