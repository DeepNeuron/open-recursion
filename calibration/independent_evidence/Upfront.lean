import Race
namespace Evidence

def majority (a b c : Bool) := if a=b then a else c
def triple (i j k : Idx) : Plan :=
  .vote i fun a => .vote j fun b => .vote k fun c => .done (majority a b c)
def apart (p : Option Edge) (i j : Idx) :=
  ∀ r, p = some r → inside r i = true → inside r j = true → False

theorem three {v : Votes} {p : Option Edge} {t : Bool} (h : legal v p t)
    {i j k : Idx} (ij : i ≠ j) (ik : i ≠ k) (jk : j ≠ k)
    (a : apart p i j) (b : apart p i k) (c : apart p j k) (e : Nat) :
    safe v p t e (triple i j k) := by
  have ex {x y : Idx} (ne : x ≠ y) (d : apart p x y) : v x = t ∨ v y = t := by
    by_cases hx : v x = t
    · exact .inl hx
    by_cases hy : v y = t
    · exact .inr hy
    obtain ⟨r,u,w,z⟩ := h x y ne hx hy
    exact False.elim (d r u w z)
  have m : ∀ x y z u : Bool, (x=u ∨ y=u) → (x=u ∨ z=u) → (y=u ∨ z=u) →
      majority x y z = u := by decide
  exact m _ _ _ _ (ex ij a) (ex ik b) (ex jk c)

def ab : Edge := (0,true)
def ac : Edge := (1,true)
def bc : Edge := (2,false)
def early (e : Nat) :=
  race ab e (triple 1 2 3) (fun x =>
    race ac e (triple 1 2 3) (fun y =>
      race bc e (triple 0 2 3) (fun _ => triple 0 1 2) y 0 0) x 0 0) (4*e+3) 0 0

theorem triple_size (i j k : Idx) (n : Nat) : compact (triple i j k) n := by
  constructor
  · simp [triple,ordered,plain]
  · simp [triple,depth]

theorem early_size (e : Nat) : compact (early e) (4*e+3) := by
  apply race_size _ _ _ _ (triple_size _ _ _ _)
  intro j
  apply race_size _ _ _ _ (triple_size _ _ _ _)
  intro k
  exact race_size _ _ _ _ (triple_size _ _ _ _) (fun _ => triple_size _ _ _ _) _ _ _

theorem early_ok (e : Nat) : solves e (early e) := by
  intro v p t h
  apply race_ok (2*(e+1)) _ _ _ _ _ _ (by omega) (by omega) _ _
  · intro ha g
    simp [answer] at ha
    subst p
    apply three h (by decide) (by decide) (by decide) <;> simp [apart,inside,ab,side] <;> decide
  · intro ha j g hj hg
    apply race_ok (e+1) _ _ _ _ _ _ (by omega) (by omega) _ _
    · intro hb u
      simp [answer] at hb
      subst p
      apply three h (by decide) (by decide) (by decide) <;> simp [apart,inside,ac,side] <;> decide
    · intro hb k u hk hu
      apply race_ok 0 _ _ _ _ _ _ (by omega) (by omega) _ _
      · intro hc r
        simp [answer] at hc
        subst p
        apply three h (by decide) (by decide) (by decide) <;> simp [apart,inside,bc,side] <;> decide
      · intro hc _ r _ _
        apply three h (by decide) (by decide) (by decide) <;>
          rintro ⟨c,b⟩ rfl a z <;>
          have w := (by decide : ∀ q : Cut, q=0 ∨ q=1 ∨ q=2) c <;>
          rcases w with rfl|rfl|rfl <;> cases b <;>
          simp [answer,ab,ac,bc,inside,side] at ha hb hc a z
      · simp <;> omega
      · simp <;> omega
    · simp <;> omega
    · simp <;> omega
  · simp <;> omega
  · simp <;> omega

theorem upfront_optimum (e : Nat) :
    (∃ a, ordered a ∧ solves e a ∧ depth a = 4*e+6) ∧
    ∀ a, ordered a → solves e a → 4*e+6 ≤ depth a :=
  ⟨⟨early e,(early_size e).1,early_ok e,Nat.le_antisymm (early_size e).2
    (upfront_lower e _ (early_size e).1 (early_ok e))⟩,upfront_lower e⟩
end Evidence
#print axioms Evidence.upfront_optimum
