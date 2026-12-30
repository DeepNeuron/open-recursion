namespace Relay

theorem pack {p : Prop} (a b c d : p) : (p ∧ p) ∧ (p ∧ p) :=
  ⟨⟨a, b⟩, ⟨c, d⟩⟩

theorem home (p : Prop) (a b c d : p) : (p ∧ p) ∧ (p ∧ p) :=
  pack a b c d

theorem turn (p : Prop) (a b c d : p) : (p ∧ p) ∧ (p ∧ p) :=
  pack b c a d

theorem mirror (p : Prop) (a b c d : p) : (p ∧ p) ∧ (p ∧ p) :=
  pack b a c d

end Relay
