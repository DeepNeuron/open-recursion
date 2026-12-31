import Std

/-! A world includes any fixed hidden fault identity. A probe may admit
several possible responses in a world. Only the label must be recovered. -/
namespace Intervention

section General
variable {W Action Reply Label : Type}
variable (allowed : W → Action → Reply → Prop) (label : W → Label)

/-- A depth-bounded adaptive protocol, padded with ignored actions if needed.
The most recent reply is at the front of the history. -/
abbrev Policy (A R : Type) := List (List R → A)

def together (w u : W) : Policy Action Reply → List Reply → Prop
  | [], _ => True
  | f :: fs, h => ∃ r, allowed w (f h) r ∧ allowed u (f h) r ∧
      together w u fs (r :: h)

def identifies (p : Policy Action Reply) :=
  ∀ w u, together allowed w u p [] → label w = label u

/-- An adversary can follow both worlds down any decision tree. -/
theorem mimic (w u : W) (p : Policy Action Reply) (h : List Reply)
    (common : ∀ a, ∃ r, allowed w a r ∧ allowed u a r) :
    together allowed w u p h := by
  induction p generalizing h with
  | nil => trivial
  | cons f _ ih =>
    obtain ⟨r,a,b⟩ := common (f h)
    exact ⟨r,a,b,ih _⟩

def fixed (qs : List Action) : Policy Action Reply := qs.map (fun q _ => q)

theorem fixed_iff (w u : W) (qs : List Action) (h : List Reply) :
    together allowed w u (fixed qs) h ↔
    ∀ a ∈ qs, ∃ r, allowed w a r ∧ allowed u a r := by
  induction qs generalizing h with
  | nil => simp [fixed,together]
  | cons q qs ih =>
    change (∃ r, allowed w q r ∧ allowed u q r ∧
      together allowed w u (fixed qs) (r::h)) ↔ _
    simp only [ih,List.forall_mem_cons]
    constructor
    · rintro ⟨r,a,b,c⟩
      exact ⟨⟨r,a,b⟩,c⟩
    · rintro ⟨⟨r,a,b⟩,c⟩
      exact ⟨r,a,b,c⟩

/-- For a finite menu, adaptation can reduce cost but cannot make identification
possible unless every pair of conflicting worlds has a separating action.
No assumption of independence between the audit and the witness is used. -/
theorem criterion (menu : List Action) (complete : ∀ a, a ∈ menu) :
    (∃ p, identifies allowed label p) ↔
    ∀ w u, label w ≠ label u →
      ∃ a ∈ menu, ¬ ∃ r, allowed w a r ∧ allowed u a r := by
  constructor
  · rintro ⟨p,hp⟩ w u diff
    apply Classical.byContradiction
    intro bad
    apply diff
    apply hp
    apply mimic
    intro a
    apply Classical.byContradiction
    exact fun h => bad ⟨a,complete a,h⟩
  · intro sep
    refine ⟨fixed menu, ?_⟩
    intro w u both
    apply Classical.byContradiction
    intro diff
    obtain ⟨a,ha,impossible⟩ := sep w u diff
    exact impossible ((fixed_iff allowed w u menu []).mp both a ha)

/-- Common replies to every available action defeat every adaptive policy. -/
theorem audit_blind (w u : W) (diff : label w ≠ label u)
    (common : ∀ a, ∃ r, allowed w a r ∧ allowed u a r) (p : Policy Action Reply) :
    ¬ identifies allowed label p :=
  fun ok => diff (ok w u (mimic allowed w u p [] common))
end General

abbrev Port := Fin 4
abbrev Link := Fin 7
abbrev World := Link × Port

/-- 0 = none, then AB AC AD BC BD CD. -/
def endpoints (w : Link) : Port × Port :=
  match w.val with
  | 1 => (0,1)
  | 2 => (0,2)
  | 3 => (0,3)
  | 4 => (1,2)
  | 5 => (1,3)
  | 6 => (2,3)
  | _ => (0,0)

structure Probe where
  pulse : Fin 16
  wire : Port → Port
  distinct : ∀ i j, wire i = wire j → i = j

/-- OR coupling produces a residual only at the unpulsed end of a split pair.
For topology 0 both indices coincide, so it can never be split. -/
def spill (q : Probe) (w : Link) : Option Port :=
  let (i,j) := endpoints w
  let x := q.pulse.val.testBit i.val
  let y := q.pulse.val.testBit j.val
  if x == y then none else some (q.wire (if x then j else i))

def bit (i : Port) : Nat := 2^i.val
def clean (q : Probe) (w : Link) : Nat :=
  match spill q w with
  | none => 0
  | some i => bit i

/-- Subtract the known pulse pattern by XOR. The same reader can flip its
bit on any subset of the rounds, including none of them. -/
def accepts (w : World) (q : Probe) (r : Nat) : Prop :=
  r = clean q w.1 ∨ r = clean q w.1 ^^^ bit w.2

abbrev Plan := Policy Probe Nat
def solves (p : Plan) := identifies accepts Prod.fst p

theorem quiet (q : Probe) : spill q 0 = none := by simp [spill,endpoints]
theorem zero (q : Probe) : clean q 0 = 0 := by simp [clean,quiet]

theorem collide (q : Probe) (w : Link) (f g : Port)
    (cover : ∀ r, spill q w = some r → r = f ∨ r = g) :
    ∃ y, accepts (w,f) q y ∧ accepts (0,g) q y := by
  simp only [accepts,zero,Nat.zero_xor]
  cases h : spill q w with
  | none => exact ⟨0,Or.inl (by simp [clean,h]),Or.inl rfl⟩
  | some r =>
    rcases cover r h with rfl|rfl
    · exact ⟨0,Or.inr (by simp [clean,h]),Or.inl rfl⟩
    · exact ⟨bit r,Or.inl (by simp [clean,h]),Or.inr rfl⟩

/-- A fixed mapping of ports to readers cannot distinguish AB from no link.
The same two hidden worlds suffice for every action on the common path. -/
theorem fixed_wiring (wire : Port → Port) (p : Plan)
    (stable : ∀ f ∈ p, ∀ h, (f h).wire = wire) : ¬ solves p := by
  intro ok
  have all (l : Plan) (h : List Nat) (same : ∀ f ∈ l, ∀ t, (f t).wire = wire) :
      together accepts (1,wire 0) (0,wire 1) l h := by
    induction l generalizing h with
    | nil => trivial
    | cons f fs ih =>
      have cover : ∀ r, spill (f h) 1 = some r → r = wire 0 ∨ r = wire 1 := by
        intro r hr
        simp only [spill,same f (by simp) h] at hr
        split at hr
        · contradiction
        · cases ht : (f h).pulse.val.testBit (endpoints 1).1.val <;>
            simp [ht] at hr <;> subst r
          · exact Or.inl rfl
          · exact Or.inr rfl
      obtain ⟨r,a,b⟩ := collide _ _ _ _ cover
      exact ⟨r,a,b,ih _ (fun g hg => same g (by simp [hg]))⟩
  exact (by decide : (1 : Link) ≠ 0) (ok _ _ (all p [] stable))

end Intervention
