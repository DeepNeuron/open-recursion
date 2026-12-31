import Std

namespace ValueTraces

variable {V G : Type}

/-- A nonempty chain of witnessed strict choices, all for the same actor. -/
inductive Path (E : V → V → Prop) : V → V → Prop
  | edge {x y} : E x y → Path E x y
  | chain {x y z} : Path E x y → Path E y z → Path E x z

def Acyclic (E : V → V → Prop) := ∀ x, ¬ Path E x x

structure Fits (E R : V → V → Prop) : Prop where
  strict : ∀ x, ¬ R x x
  trans : ∀ {x y z}, R x y → R y z → R x z
  extendsEdge : ∀ {x y}, E x y → R x y

variable {E R : V → V → Prop} {x y : V}

theorem implied (h : Fits E R) (p : Path E x y) : R x y := by
  induction p with
  | edge e => exact h.extendsEdge e
  | chain _ _ a b => exact h.trans a b

theorem feasible : (∃ R, Fits E R) ↔ Acyclic E := by
  constructor
  · rintro ⟨R,h⟩ a p
    exact h.strict a (implied h p)
  · intro ac
    exact ⟨Path E, ac, Path.chain, Path.edge⟩

private def weak (E : V → V → Prop) (x y : V) := x = y ∨ Path E x y

private theorem concat {a b c : V} (p : weak E a b) (q : weak E b c) : weak E a c := by
  rcases p with rfl | p
  · exact q
  rcases q with rfl | q
  · exact .inr p
  exact .inr (.chain p q)

/-- Explicit extension by x above y. A new chain uses the added link
    at most once because y cannot already reach x. -/
theorem extend_iff (ne : x ≠ y) :
    (∃ R, Fits E R ∧ R x y) ↔ Acyclic E ∧ ¬ Path E y x := by
  constructor
  · rintro ⟨R,h,r⟩
    exact ⟨feasible.mp ⟨R,h⟩, fun p => h.strict x (h.trans r (implied h p))⟩
  · rintro ⟨ac,no⟩
    have stop : ¬ weak E y x := fun p => p.elim (Ne.symm ne) no
    let T := fun a b => Path E a b ∨ (weak E a x ∧ weak E y b)
    refine ⟨T, ⟨?_,?_,fun e => .inl (.edge e)⟩, .inr ⟨.inl rfl,.inl rfl⟩⟩
    · rintro a (p|⟨l,r⟩)
      · exact ac a p
      · exact stop (concat r l)
    · rintro a b c (p|⟨l,r⟩) (q|⟨u,v⟩)
      · exact .inl (.chain p q)
      · exact .inr ⟨concat (.inr p) u,v⟩
      · exact .inr ⟨l,concat r (.inr q)⟩
      · exact False.elim (stop (concat r u))

/-- A source can support many edges and an edge can have many sources. -/
abbrev Archive (V G : Type) := G → V → V → Prop
abbrev Policy (G : Type) := (G → Prop) → Prop

def keep (D : Archive V G) (bad : G → Prop) (x y : V) :=
  ∃ g, ¬ bad g ∧ D g x y

def Admissible (D : Archive V G) (allow : Policy G) (R : V → V → Prop) :=
  ∃ bad, allow bad ∧ Fits (keep D bad) R

def Forced (D : Archive V G) (allow : Policy G) (x y : V) :=
  (∃ R, Admissible D allow R) ∧ ∀ R, Admissible D allow R → R x y

def Possible (D : Archive V G) (allow : Policy G) (x y : V) :=
  ∃ R, Admissible D allow R ∧ R x y

variable {D : Archive V G} {allow : Policy G}

theorem possible_iff (ne : x ≠ y) :
    Possible D allow x y ↔
    ∃ bad, allow bad ∧ Acyclic (keep D bad) ∧ ¬ Path (keep D bad) y x := by
  constructor
  · rintro ⟨R,⟨b,p,h⟩,r⟩
    exact ⟨b,p,(extend_iff ne).mp ⟨R,h,r⟩⟩
  · rintro ⟨b,p,h⟩
    obtain ⟨R,f,r⟩ := (extend_iff ne).mpr h
    exact ⟨R,⟨b,p,f⟩,r⟩

/-- The existence clause prevents inconsistent evidence from proving
    every possible priority. -/
theorem recovery :
    Forced D allow x y ↔
    (∃ bad, allow bad ∧ Acyclic (keep D bad)) ∧
    ∀ bad, allow bad → Acyclic (keep D bad) → Path (keep D bad) x y := by
  constructor
  · rintro ⟨⟨R,b,p,h⟩,all⟩
    refine ⟨⟨b,p,feasible.mp ⟨R,h⟩⟩,?_⟩
    intro u ok ac
    exact all (Path (keep D u)) ⟨u,ok,ac,Path.chain,Path.edge⟩
  · rintro ⟨⟨b,p,h⟩,all⟩
    obtain ⟨R,f⟩ := feasible.mpr h
    refine ⟨⟨R,b,p,f⟩,?_⟩
    rintro S ⟨u,q,g⟩
    exact implied g (all u q (feasible.mp ⟨S,g⟩))

theorem wider (lo hi : Policy G) (w : ∀ b, lo b → hi b)
    (h : Forced D hi x y) (live : ∃ R, Admissible D lo R) :
    Forced D lo x y := by
  refine ⟨live,?_⟩
  rintro R ⟨b,p,f⟩
  exact h.2 R ⟨b,w b p,f⟩

theorem no_flip (lo hi : Policy G) (w : ∀ b, lo b → hi b)
    (h : Forced D lo x y) : ¬ Forced D hi y x := by
  intro rev
  obtain ⟨R,b,p,f⟩ := h.1
  have a := h.2 R ⟨b,p,f⟩
  have z := rev.2 R ⟨b,w b p,f⟩
  exact f.strict x (f.trans a z)

end ValueTraces
