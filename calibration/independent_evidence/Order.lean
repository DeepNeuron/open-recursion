import Upper
namespace Evidence

def plain : Plan → Prop
  | .done _ => True
  | .vote _ f => ∀ b, plain (f b)
  | .audit .. => False
def ordered : Plan → Prop
  | .done _ => True
  | .vote _ f => ∀ b, plain (f b)
  | .audit _ f => ∀ b, ordered (f b)

theorem indist {v : Votes} {p q : Option Edge} {t u : Bool} (ne : t ≠ u)
    (a : Plan) (h : plain a) (e g : Nat) (x : safe v p t e a) (y : safe v q u g a) :
    False := by
  induction a with
  | done _ => exact ne (Eq.trans (Eq.symm x) y)
  | vote i f ih => exact ih (v i) (h _) x y
  | audit _ _ _ => exact h

def full (p : Edge) (e : Nat) (a : Plan) :=
  ∀ v t, legal v (some p) t → safe v (some p) t e a

theorem onward {p : Edge} {e : Nat} {q : Edge} {f : Bool → Plan}
    (h : full p e (.audit q f)) (b : Bool) (ok : loss (answer (some p) q) b ≤ e) :
    full p (e-loss (answer (some p) q) b) (f b) := by
  intro v t leg
  have a := h v t leg
  rw [safe] at a
  exact a b ok

theorem need_audits (a : Plan) (h : ordered a) (c : Cut) (e g : Nat)
    (x : full (c,true) e a) (y : full (c,false) g a) : e+g+4 ≤ depth a := by
  have must : ¬ plain a := by
    intro hp
    exact indist (by decide : (! (true == true)) ≠ (! (false == true))) a hp e g
      (x _ _ (split_ok c 0 true)) (y _ _ (split_ok c 0 false))
  induction a generalizing e g with
  | done _ => exact False.elim (must trivial)
  | vote i f _ => exact False.elim (must h)
  | audit r f ih =>
    rw [depth]
    let p : Edge := (c,true)
    let q : Edge := (c,false)
    by_cases he : e+g = 0
    · let b := answer (some p) r
      have m := onward x b (by change loss (answer (some p) r) (answer (some p) r) ≤ _; simp [loss])
      have u := need_votes (f b) (some p) .empty (fun v t _ l => ⟨_, m v t l⟩)
      simp only [seen] at u
      have := branch f b
      omega
    let b := if e = 0 then answer (some p) r else answer (some q) r
    have cost : loss (answer (some p) r) b ≤ e ∧ loss (answer (some q) r) b ≤ g ∧
        loss (answer (some p) r) b + loss (answer (some q) r) b ≤ 1 := by
      by_cases z : e = 0 <;> simp [b,z,loss] <;> split <;> omega
    have m := onward x b cost.1
    have n := onward y b cost.2.1
    have hp : ¬ plain (f b) := fun t =>
      indist (by decide : (! (true == true)) ≠ (! (false == true))) _ t _ _
        (m _ _ (split_ok c 0 true)) (n _ _ (split_ok c 0 false))
    have lo := ih b (h b) _ _ m n hp
    have := branch f b
    unfold p q at cost
    omega

theorem still_open (l : Bills) (e : Nat) (u : total l ≤ 3*e+2) :
    ∃ c, mass l c ≤ e := by
  unfold total at u
  by_cases a : mass l 0 ≤ e
  · exact ⟨0,a⟩
  by_cases b : mass l 1 ≤ e
  · exact ⟨1,b⟩
  exact ⟨2,by omega⟩

theorem first_phase (a : Plan) (h : ordered a) (e : Nat) (l : Bills)
    (u : total l ≤ 3*e+2) (ok : live .empty e l a) : 4*e+6 ≤ depth a + total l := by
  induction a generalizing l with
  | audit r f ih =>
    by_cases ht : total l < 3*e+2
    · have inc := add_one l r
      have m := ih false (h false) _ (by rw [inc]; omega) (next_no ok)
      rw [depth]
      omega
    · obtain ⟨c,hc⟩ := still_open l e u
      unfold mass at hc
      have lo := need_audits _ h c (e-l (c,true)) (e-l (c,false))
        (fun v t leg => ok v _ t trivial leg (by omega))
        (fun v t leg => ok v _ t trivial leg (by omega))
      omega
  | done _ | vote _ _ _ =>
    obtain ⟨c,hc⟩ := still_open l e u
    unfold mass at hc
    have X := ok _ _ _ trivial (split_ok c 0 true) (by omega)
    have Y := ok _ _ _ trivial (split_ok c 0 false) (by omega)
    exact False.elim (indist (by decide : (! (true == true)) ≠ (! (false == true))) _ (by exact h) _ _ X Y)

theorem upfront_lower (e : Nat) (a : Plan) (h : ordered a) (ok : solves e a) :
    4*e+6 ≤ depth a := by
  have w : live .empty e (fun _ => 0) a := fun v p t _ leg _ => ok v (some p) t leg
  simpa [total,mass] using first_phase a h e (fun _ => 0) (by simp [total,mass]) w

end Evidence
#print axioms Evidence.upfront_lower
