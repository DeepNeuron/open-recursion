import Probes
namespace Freedom
open Key

-- A hidden coordinate change may independently exchange the two representatives
-- in each class but it must respect the reset state. The laboratory operation
-- is coupled in the new coordinates. Its action on the old coordinates is c.
def Wiring (p c : Control) : Prop :=
  (∀ x y, p x = p y → x = y) ∧ p home = home ∧
  (∀ x, view (p x) = view x) ∧ (∀ x, p (c x) = couple (p x))

theorem anchors {p c : Control} (h : Wiring p c) :
    p home = home ∧ p (twin home) = twin home := by
  refine ⟨h.2.1,?_⟩
  rcases (paired _ _).mp (h.2.2.1 (twin home)) with e|e
  · exact e
  · have bad : p (twin home) = home := by
      have t : ∀ x, twin (twin x) = x := by intro x; simp [twin]
      rw [← t (p (twin home)),e]
      rfl
    exact False.elim ((by decide : twin home ≠ home) (h.1 _ _ (bad.trans h.2.1.symm)))

theorem calibrated_view {p c : Control} (h : Wiring p c) (x : Cell) :
    view (c x) = view (couple (p x)) := by
  rw [← h.2.2.1 (c x),h.2.2.2]

def robust : Word := [B,A,B,A,C,A]
theorem robust_probe {p q c d : Control} (hc : Wiring p c) (hd : Wiring q d) :
    read (sys orbit c) robust = false ∧ read (sys echo d) robust = true := by
  have o := calibrated_view hc home
  have e := calibrated_view hd (twin home)
  rw [(anchors hc).1] at o
  rw [(anchors hd).2] at e
  exact ⟨congrArg Prod.snd o,congrArg Prod.snd e⟩

def shift (x : Cell) : Cell :=
  if view x = (false,false) then twin x else x
def alt : Control := shift ∘ couple ∘ shift

theorem allowed : Wiring id couple ∧ Wiring shift alt := by
  have inv (x : Cell) : shift (shift x) = x := by
    rcases x with ⟨l,r,s⟩
    cases l <;> cases r <;> cases s <;> decide
  refine ⟨⟨fun _ _ e => e,rfl,fun _ => rfl,fun _ => rfl⟩,?_,rfl,?_,?_⟩
  · intro x y h
    exact (inv x).symm.trans ((congrArg shift h).trans (inv y))
  · rintro ⟨l,r,s⟩
    cases l <;> cases r <;> cases s <;> decide
  · intro x
    exact inv _

theorem five_fragile : read (sys orbit alt) [B,A,A,C,A] = false ∧
    read (sys echo alt) [B,A,A,C,A] = true := by decide

-- Along the calibrated Echo transcript, keep any Orbit wiring with
-- matching observations. It is essential to retain the SAME choice
-- along an entire branch, even if actions depend on all previous outputs.
abbrev O := sys orbit couple
abbrev U := sys orbit alt
abbrev E := sys echo couple

def shield (x u y : Cell) (i j : Bool) : Nat → Bool
  | 0 => (i && (x.1 == y.1)) || (j && (u.1 == y.1))
  | n+1 =>
    let go := fun k => shield (O.move x k) (U.move u k) (E.move y k)
      (i && (x.1 == y.1)) (j && (u.1 == y.1)) n
    go A && go B && go C && go Reset

theorem sound {P : Type} (policy : P → Bool → Key × P) (n : Nat) (p : P)
    (x u y : Cell) (i j : Bool) (h : shield x u y i j n = true) :
    (i=true ∧ trace O policy p x n = trace E policy p y n) ∨
    (j=true ∧ trace U policy p u n = trace E policy p y n) := by
  induction n generalizing p x u y i j with
  | zero =>
    simp only [shield,Bool.or_eq_true,Bool.and_eq_true,beq_iff_eq] at h
    simpa only [trace,List.cons.injEq,and_true,O,U,E,sys] using h
  | succ n ih =>
    simp only [shield,Bool.and_eq_true] at h
    have go (k : Key) : shield (O.move x k) (U.move u k) (E.move y k)
        (i && (x.1 == y.1)) (j && (u.1 == y.1)) n = true := by
      cases k
      · exact h.1.1.1
      · exact h.1.1.2
      · exact h.1.2
      · exact h.2
    rcases ih (policy p y.1).2 _ _ _ _ _ (go (policy p y.1).1) with ⟨b,t⟩|⟨b,t⟩
    · simp only [Bool.and_eq_true,beq_iff_eq] at b
      refine Or.inl ⟨b.1,?_⟩
      simp only [trace,O,U,E,sys,b.2]
      exact congrArg (List.cons _) t
    · simp only [Bool.and_eq_true,beq_iff_eq] at b
      refine Or.inr ⟨b.1,?_⟩
      simp only [trace,O,U,E,sys,b.2]
      exact congrArg (List.cons _) t

set_option maxHeartbeats 2500000 in
theorem adaptive_lower {P : Type} (policy : P → Bool → Key × P) (p : P) :
    trace O policy p home 5 = trace E policy p home 5 ∨
    trace U policy p home 5 = trace E policy p home 5 := by
  have h : shield home home home true true 5 = true := by decide
  exact (sound policy 5 p _ _ _ _ _ h).imp And.right And.right
end Freedom
