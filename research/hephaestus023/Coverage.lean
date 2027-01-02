import Init

namespace Invention
variable {E X : Type} (allowed : E → X → Bool) (chosen : E → Prop)

-- Every pair surviving the suite survives the whole language.
def Complete : Prop :=
  ∀ x, (∀ e, chosen e → allowed e x = true) → ∀ e, allowed e x = true

-- Unnormalized omitted mass. Each entry carries an arbitrary ticket count.
def mass (e : E) : List (X × Nat) → Nat
  | [] => 0
  | (x,n) :: rest => (if allowed e x then 0 else n) + mass e rest

theorem massPositive (e : E) (law : List (X × Nat)) :
    0 < mass allowed e law ↔
    ∃ p ∈ law, 0 < p.2 ∧ allowed e p.1 = false := by
  induction law with
  | nil => simp [mass]
  | cons p rest ih =>
    rcases p with ⟨x,n⟩
    have plus : ∀ a b : Nat, 0 < a + b ↔ 0 < a ∨ 0 < b := by intros; omega
    cases h : allowed e x <;> simp [mass, h, plus, ih]

-- If coverage fails, a single ticket at a missed pair fools every chosen word.
theorem completeIff : Complete allowed chosen ↔
    ∀ law, (∃ e, 0 < mass allowed e law) →
      ∃ e, chosen e ∧ 0 < mass allowed e law := by
  constructor
  · rintro cover law ⟨e,h⟩
    obtain ⟨p,mem,pos,bad⟩ := (massPositive allowed e law).mp h
    apply Classical.byContradiction
    intro none
    have survives : ∀ a, chosen a → allowed a p.1 = true := by
      intro a ha
      cases v : allowed a p.1 with
      | true => rfl
      | false => exact False.elim (none ⟨a, ha,
          (massPositive allowed a law).mpr ⟨p,mem,pos,v⟩⟩)
    exact Bool.noConfusion (bad.symm.trans (cover p.1 survives e))
  · intro catches x survives e
    cases h : allowed e x with
    | true => rfl
    | false =>
      obtain ⟨a,ha,pos⟩ := catches [(x,1)] ⟨e, by simp [mass, h]⟩
      simp [mass, survives a ha] at pos

-- Two suffixes with identical final labels can share all search predecessors.
theorem prepend {S C : Type} (u v : S → C) (same : ∀ s, u s = v s)
    (action : S → S) : ∀ s, u (action s) = v (action s) :=
  fun s => same (action s)

-- If the word is announced first, the detecting word has to work for
-- every member of the alternative class. Otherwise choose a survivor per word.
theorem reactiveIff [Inhabited X] (alt : X → Prop) :
    (∀ source : E → X, (∀ e, chosen e → alt (source e)) →
      ∃ e, chosen e ∧ allowed e (source e) = false) ↔
    ∃ e, chosen e ∧ ∀ x, alt x → allowed e x = false := by
  classical
  constructor
  · intro detects
    apply Classical.byContradiction
    intro no
    have surviving : ∀ e : {e // chosen e}, ∃ x, alt x ∧ allowed e.val x = true := by
      intro e
      apply Classical.byContradiction
      intro h
      apply no
      refine ⟨e.val, e.property, ?_⟩
      intro x hx
      cases p : allowed e.val x with
      | true => exact False.elim (h ⟨x, hx, p⟩)
      | false => rfl
    -- An unchosen word also needs a default value for a total source.
    let src := fun e => if h : chosen e then Classical.choose (surviving ⟨e,h⟩)
                        else default
    obtain ⟨e,he,h⟩ := detects src (by
      intro a ha
      simpa only [src, dif_pos ha] using (Classical.choose_spec (surviving ⟨a,ha⟩)).1)
    have ok : allowed e (src e) = true := by
      simpa only [src, dif_pos he] using (Classical.choose_spec (surviving ⟨e,he⟩)).2
    exact Bool.noConfusion (h.symm.trans ok)
  · rintro ⟨e,he,h⟩ src hs
    exact ⟨e,he,h _ (hs e he)⟩

#print axioms massPositive
#print axioms completeIff
#print axioms prepend
#print axioms reactiveIff
end Invention
