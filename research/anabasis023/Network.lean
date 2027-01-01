import Init

namespace Becoming
variable {V : Type}

abbrev Network (V : Type) := List (V × V)

/-- A colouring constant on every edge must be constant everywhere.
    No start point, traversal or degree bound is part of this definition. -/
def Solid (g : Network V) (c : V → Bool) := ∀ e ∈ g, c e.1 = c e.2
def Connected (g : Network V) := ∀ c, Solid g c → ∀ x y, c x = c y

def cost (w : V → V → Nat) (g : Network V) :=
  (g.map fun e => w e.1 e.2).sum

/-- Slack k means no connected competitor beats g by more than k. -/
def Within (w : V → V → Nat) (g : Network V) (k : Nat) :=
  Connected g ∧ ∀ h, Connected h → cost w g ≤ cost w h + k

theorem solidCons (a b : V) (g : Network V) (c : V → Bool) :
    Solid ((a,b)::g) c ↔ c a = c b ∧ Solid g c := by
  simp [Solid]

/-- Removing a link and reconnecting via one side of a third vertex
    always works for at least one of the two replacement links. -/
theorem exchange (a b m : V) (rest : Network V)
    (h : Connected ((a,b)::rest)) :
    Connected ((a,m)::rest) ∨ Connected ((m,b)::rest) := by
  classical
  by_cases first : Connected ((a,m)::rest)
  · exact Or.inl first
  right
  intro d hd x y
  obtain ⟨mb,rd⟩ := (solidCons _ _ _ _).mp hd
  by_cases ab : d a = d b
  · exact h d ((solidCons _ _ _ _).mpr ⟨ab,rd⟩) x y
  exfalso
  apply first
  intro c hc u v
  obtain ⟨am,rc⟩ := (solidCons _ _ _ _).mp hc
  by_cases eq : c a = c b
  · exact h c ((solidCons _ _ _ _).mpr ⟨eq,rc⟩) u v
  let mix := fun i => xor (c i) (d i)
  have fixed : Solid rest mix := by
    intro e he
    unfold mix
    rw [rc e he, rd e he]
  have both : mix a = mix b := by
    unfold mix
    cases ha : c a <;> cases hb : c b <;> cases da : d a <;> cases db : d b <;>
      simp_all
  have collision := h mix ((solidCons _ _ _ _).mpr ⟨both,fixed⟩) a m
  unfold mix at collision
  rw [← am, mb] at collision
  cases z : c a <;> simp [z] at collision <;> contradiction

private theorem sumJoin (s t : List Nat) : (s ++ t).sum = s.sum + t.sum := by
  induction s with
  | nil => simp
  | cons a s ih => simp [ih, Nat.add_assoc]

/-- If both pieces are sufficiently cheaper, even a near-optimal
    network cannot use the direct link. No tree assumption. -/
theorem excludesLink {w : V → V → Nat} {g : Network V} {k : Nat}
    (h : Within w g k) (a b m : V)
    (left : w a m + k < w a b) (right : w m b + k < w a b) :
    (a,b) ∉ g := by
  intro has
  obtain ⟨s,t,e⟩ := List.append_of_mem has
  subst g
  have rearranged : Connected ((a,b)::(s ++ t)) := by
    intro c hc
    apply h.1 c
    intro edge he
    apply hc edge
    simp only [List.mem_append, List.mem_cons] at he ⊢
    rcases he with p | p | p
    · exact .inr (.inl p)
    · exact .inl p
    · exact .inr (.inr p)
  rcases exchange a b m _ rearranged with ha | hb
  · have better := h.2 _ ha
    simp only [cost,List.map_append,List.map_cons,sumJoin,List.sum_cons] at better
    omega
  · have better := h.2 _ hb
    simp only [cost,List.map_append,List.map_cons,sumJoin,List.sum_cons] at better
    omega


/-- A local cost certificate for a proposed numbering. The numbering
    is a witness to test against the network, not a required input. -/
def Shortcuts (w : V → V → Nat) (rank : V → Nat) (k : Nat) :=
  ∀ a b, (rank a + 1 < rank b ∨ rank b + 1 < rank a) →
    ∃ m, w a m + k < w a b ∧ w m b + k < w a b

variable {w : V → V → Nat} {g : Network V} {k : Nat} {rank : V → Nat}

theorem localOnly (near : Within w g k) (cert : Shortcuts w rank k)
    (e : V × V) (mem : e ∈ g) :
    rank e.1 ≤ rank e.2 + 1 ∧ rank e.2 ≤ rank e.1 + 1 := by
  apply Classical.byContradiction
  intro bad
  obtain ⟨m,l,r⟩ := cert e.1 e.2 (by omega)
  exact excludesLink near e.1 e.2 m l r mem

/-- Crossing each boundary requires the actual consecutive link.
    Together with localOnly this specifies the whole simple graph. -/
theorem forcedLine (near : Within w g k) (cert : Shortcuts w rank k)
    (inj : ∀ x y, rank x = rank y → x = y)
    (a b : V) (next : rank b = rank a + 1) :
    (a,b) ∈ g ∨ (b,a) ∈ g := by
  apply Classical.byContradiction
  intro missing
  let c := fun x => decide (rank x ≤ rank a)
  have solid : Solid g c := by
    rintro ⟨u,v⟩ mem
    have h := localOnly near cert (u,v) mem
    change rank u ≤ rank v + 1 ∧ rank v ≤ rank u + 1 at h
    have uv : ¬ (rank u = rank a ∧ rank v = rank b) := by
      rintro ⟨hu,hv⟩
      exact missing (.inl (by rw [← inj u a hu, ← inj v b hv]; exact mem))
    have vu : ¬ (rank u = rank b ∧ rank v = rank a) := by
      rintro ⟨hu,hv⟩
      exact missing (.inr (by rw [← inj u b hu, ← inj v a hv]; exact mem))
    change decide (rank u ≤ rank a) = decide (rank v ≤ rank a)
    simp only [decide_eq_decide]
    omega
  have impossible := near.1 c solid a b
  simp [c, next] at impossible
  omega

/-- A cut witness for disconnection after deleting m. -/
def Separates (g : Network V) (a m b : V) :=
  ∃ c : V → Bool, c a ≠ c b ∧
    ∀ e ∈ g, e.1 ≠ m → e.2 ≠ m → c e.1 = c e.2

theorem forcedMiddle (near : Within w g k) (cert : Shortcuts w rank k)
    (inj : ∀ x y, rank x = rank y → x = y)
    (a m b : V) (am : rank a < rank m) (mb : rank m < rank b) :
    Separates g a m b := by
  refine ⟨fun x => decide (rank x < rank m), ?_, ?_⟩
  · simp [am, Nat.not_lt.mpr (Nat.le_of_lt mb)]
  · intro e mem left right
    have l : rank e.1 ≠ rank m := fun h => left (inj _ _ h)
    have r : rank e.2 ≠ rank m := fun h => right (inj _ _ h)
    have edge := localOnly near cert e mem
    simp only [decide_eq_decide]
    omega

end Becoming

#print axioms Becoming.exchange
#print axioms Becoming.excludesLink
#print axioms Becoming.localOnly
#print axioms Becoming.forcedLine
#print axioms Becoming.forcedMiddle

namespace Becoming
variable {V : Type}

/-- Along a candidate line whose distances add across intervening sites,
    no positive reweighting that retains additivity can spoil the certificate. -/
theorem additiveLine (w : V → V → Nat) (r : V → Nat)
    (between : ∀ x z, r x + 1 < r z → ∃ y, r x < r y ∧ r y < r z)
    (symm : ∀ x y, w x y = w y x)
    (positive : ∀ x y, r x < r y → 0 < w x y)
    (add : ∀ x y z, r x < r y → r y < r z → w x z = w x y + w y z) :
    Shortcuts w r 0 := by
  rintro a b (ab|ba)
  · obtain ⟨m,l,h⟩ := between a b ab
    have := positive _ _ l
    have := positive _ _ h
    have := add _ _ _ l h
    exact ⟨m, by omega, by omega⟩
  · obtain ⟨m,l,h⟩ := between b a ba
    have := positive _ _ l
    have := positive _ _ h
    have := add _ _ _ l h
    refine ⟨m, ?_, ?_⟩
    · rw [symm a m, symm a b]; omega
    · rw [symm m b, symm a b]; omega

/-- The cut certificate excludes every actual walk avoiding the middle,
    including walks with repeated vertices. -/
inductive Avoids (g : Network V) (m : V) : V → V → Prop
  | stay (x) (hx : x ≠ m) : Avoids g m x x
  | step {x y z} (hx : x ≠ m) (hy : y ≠ m)
      (edge : (x,y) ∈ g ∨ (y,x) ∈ g) (tail : Avoids g m y z) : Avoids g m x z

theorem noBypass {g : Network V} {m a b : V} (h : Separates g a m b) :
    ¬Avoids g m a b := by
  obtain ⟨c,diff,solid⟩ := h
  intro walk
  apply diff
  clear diff
  induction walk with
  | stay => rfl
  | step hx hy edge _ ih =>
    rcases edge with e|e
    · exact (solid _ e hx hy).trans ih
    · exact (solid _ e hy hx).symm.trans ih

end Becoming

#print axioms Becoming.additiveLine
#print axioms Becoming.noBypass
