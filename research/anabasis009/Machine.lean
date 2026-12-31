import Std

namespace Necessity

inductive Op where
  | stop
  | L (yes no : Nat)
  | R (yes no : Nat)
  | pulse (next : Nat)
  | left (next : Nat)
  | right (next : Nat)
  deriving DecidableEq

open Op
abbrev Code := List Op
structure State where
  pc : Nat
  a : Nat
  b : Nat

-- Cursors are represented by remaining lengths. Pulse totals are write-only.
def step (g : Code) (x y : Nat) (s : State) : Option (State × Nat) :=
  match g.getD s.pc stop with
  | stop => none
  | L i j => match s.a with
    | 0 => some (⟨j,0,s.b⟩,0)
    | a+1 => some (⟨i,a,s.b⟩,0)
  | R i j => match s.b with
    | 0 => some (⟨j,s.a,0⟩,0)
    | b+1 => some (⟨i,s.a,b⟩,0)
  | pulse i => some (⟨i,s.a,s.b⟩,1)
  | left i => some (⟨i,x,s.b⟩,0)
  | right i => some (⟨i,s.a,y⟩,0)

inductive Exec (g : Code) (x y : Nat) : State → Nat → Nat → Prop where
  | done {s} : step g x y s = none → Exec g x y s 0 0
  | go {s u t n d} : step g x y s = some (u,d) →
      Exec g x y u t n → Exec g x y s (t+1) (n+d)

def Emits (g : Code) (x y : Nat) (s : State) (n : Nat) :=
  ∃ t, Exec g x y s t n

def ProductLaw (g : Code) := ∀ x y, Emits g x y ⟨1,x,y⟩ (x*y)

variable {g : Code} {x y n t d : Nat} {s u : State}

theorem unique (h : Exec g x y s t n) {j m : Nat} (k : Exec g x y s j m) :
    t = j ∧ n = m := by
  induction h generalizing j m with
  | done e =>
    cases k with
    | done => simp
    | go f => simp [e] at f
  | go e _ ih =>
    cases k with
    | done f => simp [e] at f
    | go f r =>
      rw [e] at f
      cases f
      obtain ⟨rfl,rfl⟩ := ih r
      exact ⟨rfl,rfl⟩

theorem more (h : step g x y s = some (u,d)) (k : Emits g x y u n) :
    Emits g x y s (n+d) := by
  obtain ⟨t,r⟩ := k
  exact ⟨t+1,.go h r⟩

theorem finish (h : step g x y s = none) : Emits g x y s 0 :=
  ⟨0,.done h⟩

def OnePass (g : Code) := ∀ i, match g.getD i stop with
  | left _ | right _ => False
  | _ => True

private theorem progress (pass : OnePass g) (h : step g x y s = some (u,d)) :
    d ≤ 1 ∧ ((s.a = u.a ∧ s.b = u.b) ∨ (u.a + u.b < s.a + s.b ∧ d = 0)) := by
  unfold OnePass at pass
  specialize pass s.pc
  cases e : g.getD s.pc stop <;> simp only [step,e] at pass h <;> try contradiction
  all_goals
    cases ha : s.a <;> cases hb : s.b <;> simp [ha,hb] at h <;>
      obtain ⟨rfl,rfl⟩ := h <;> simp [ha,hb] <;> omega

private theorem inside (h : step g x y s = some (u,d)) : s.pc < g.length := by
  apply Nat.lt_of_not_ge
  intro out
  have e := List.getElem?_eq_none (l := g) (i := s.pc) (by omega)
  simp [step,List.getD_eq_getElem?_getD,e] at h

-- While both cursors stay fixed, a halting run cannot revisit an address.
-- "available" covers every still possible instruction at these cursors
-- whose remaining run is at most t steps long.
private theorem budget (pass : OnePass g) (h : Exec g x y s t n)
    (available : List Nat)
    (cover : ∀ i j m, i < g.length → j ≤ t →
      Exec g x y ⟨i,s.a,s.b⟩ j m → i ∈ available) :
    n ≤ (s.a + s.b) * g.length + available.length := by
  induction h generalizing available with
  | done => omega
  | @go s u t n d e r ih =>
    obtain ⟨hd,hp⟩ := progress pass e
    rcases hp with ⟨ha,hb⟩ | ⟨less,silent⟩
    · have here : Exec g x y s (t+1) (n+d) := .go e r
      have mem := cover s.pc _ _ (inside e) (Nat.le_refl _) here
      have tail := ih (available.erase s.pc) (by
        intro i j m hi hj run
        rw [←ha,←hb] at run
        have ne : i ≠ s.pc := by
          intro eq
          subst i
          have := (unique here run).1
          omega
        exact (List.mem_erase_of_ne ne).mpr (cover i j m hi (by omega) run))
      rw [List.length_erase_of_mem mem, ←ha, ←hb] at tail
      have pos := List.length_pos_of_mem mem
      omega
    · have tail := ih (List.range g.length) (by
        intro i j m hi _ _
        exact List.mem_range.mpr hi)
      rw [List.length_range] at tail
      have decrease := Nat.mul_le_mul_right g.length less
      rw [Nat.succ_mul] at decrease
      omega

theorem linear (pass : OnePass g) (h : Emits g x y ⟨1,x,y⟩ n) :
    n ≤ (x+y+1)*g.length := by
  obtain ⟨t,r⟩ := h
  have b := budget pass r (List.range g.length) (by
    intro i j m hi _ _
    exact List.mem_range.mpr hi)
  simpa [Nat.succ_mul] using b

theorem impossible (pass : OnePass g) : ¬ ProductLaw g := by
  intro law
  have h := linear pass (law (g.length + g.length + 1) (g.length + g.length + 1))
  simp only [Nat.add_mul,Nat.mul_add,Nat.one_mul,Nat.mul_one] at h
  omega

end Necessity
