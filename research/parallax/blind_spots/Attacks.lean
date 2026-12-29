import BlindSpot

namespace BlindSpot

/-- A hidden split can be necessary or irrelevant under identical reports.
    External admissibility evidence breaks this tie. -/
theorem twins :
    let view := fun _ : Bool => ()
    let ok := fun (split c a : Bool) => a = (split && c)
    Fits view (ok false) ∧ ¬Fits view (ok true) ∧
    ¬ ∃ alarm : Unit → Prop, (∀ split, alarm () ↔ ¬Fits view (ok split)) := by
  dsimp only
  have good : Fits (fun _ : Bool => ()) (fun c a => a = (false && c)) :=
    ⟨fun _ => false,fun _ => rfl⟩
  have bad : ¬ Fits (fun _ : Bool => ()) (fun c a => a = (true && c)) := by
    rintro ⟨f,h⟩
    have x : false = true := (h false).symm.trans (h true)
    contradiction
  refine ⟨good,bad,?_⟩
  rintro ⟨alarm,h⟩
  exact (h false).mp ((h true).mpr bad) good

/-- One binary distinction suffices in principle, but every available
    singleton test is indispensable, however large the catalog I.
    none is the default case. Each named case needs the other action. -/
theorem costly_bit (I : Type) [Nonempty I] :
    let ok := fun (c : Option I) (a : Bool) => a = c.isSome
    let view := fun _ : Option I => ()
    let question := fun (i : I) (c : Option I) => c = some i
    ¬ Fits view ok ∧ Repair view ok Bool ∧
    Fits (fun c => (view c, fun i => question i c)) ok ∧
    ∀ (Q : Type) (catalog : Q → I), (∃ i, ∀ q, catalog q ≠ i) →
      ¬Fits (fun c => (view c, fun q => question (catalog q) c)) ok := by
  classical
  dsimp only
  refine ⟨?_,⟨Option.isSome,Prod.snd,fun _ => rfl⟩,?_,?_⟩
  · rintro ⟨f,h⟩
    let i := Classical.choice (inferInstance : Nonempty I)
    have e : false = true := (h none).symm.trans (h (some i))
    contradiction
  · refine ⟨fun z => decide (∃ i, z.2 i),?_⟩
    intro c
    cases c <;> simp
  · rintro Q catalog ⟨i,missing⟩ ⟨f,h⟩
    have eq : (fun q => (none : Option I) = some (catalog q)) =
        (fun q => some i = some (catalog q)) := by
      funext q
      simp [Ne.symm (missing q)]
    have x : false = true :=
      (h none).symm.trans ((congrArg (fun r => f ((),r)) eq).trans (h (some i)))
    contradiction

end BlindSpot
