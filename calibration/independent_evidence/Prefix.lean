import Evidence
namespace Evidence

inductive Stage
  | empty
  | one (i : Idx)
  | two (i j : Idx) (h : i ≠ j)

def seen : Stage → Nat
  | .empty => 0
  | .one _ => 1
  | .two .. => 2
def agrees (v : Votes) : Stage → Prop
  | .empty => True
  | .one i => v i = true
  | .two i j _ => v i = true ∧ v j = false

theorem pad (s : Stage) : ∃ i j : Idx, i ≠ j ∧
    ∀ v : Votes, v i = true → v j = false → agrees v s := by
  cases s with
  | empty => exact ⟨0,1,by decide,fun _ _ _ => trivial⟩
  | one i =>
    let j : Idx := if i = 0 then 1 else 0
    have h : i ≠ j := by simp only [j]; split <;> simp_all
    exact ⟨i,j,h,fun _ a _ => a⟩
  | two i j h => exact ⟨i,j,h,fun _ a b => ⟨a,b⟩⟩

theorem advance (s : Stage) (k : Idx) (h : seen s < 2) :
    ∃ (r : Stage) (b : Bool), seen r ≤ seen s + 1 ∧
      ∀ v, agrees v r → agrees v s ∧ v k = b := by
  cases s with
  | empty => exact ⟨.one k,true,by simp [seen],fun _ a => ⟨trivial,a⟩⟩
  | one i =>
    by_cases e : i = k
    · subst k
      exact ⟨.one i,true,by simp [seen],fun _ a => ⟨a,a⟩⟩
    · exact ⟨.two i k e,false,by simp [seen],fun _ a => ⟨a.1,a.2⟩⟩
  | two i j _ => simp [seen] at h

theorem single (i : Idx) (p : Option Edge) (b : Bool) :
    legal (fun x => if x=i then !b else b) p b := by
  intro u v d a c
  by_cases eu : u = i
  · have ev : v ≠ i := by rw [← eu]; exact Ne.symm d
    simp [ev] at c
  · simp [eu] at a

def survives (s : Stage) (p : Option Edge) (a : Plan) :=
  ∀ v t, agrees v s → legal v p t → ∃ e, safe v p t e a

theorem need_votes (a : Plan) (p : Option Edge) (s : Stage) (ok : survives s p a) :
    3 ≤ depth a + seen s := by
  induction a generalizing s with
  | done y =>
    obtain ⟨i,j,h,w⟩ := pad s
    obtain ⟨_,x⟩ := ok _ false (w _ (by simp) (by simp [Ne.symm h])) (single i p false)
    obtain ⟨_,z⟩ := ok _ true (w _ (by simp [h]) (by simp)) (single j p true)
    exact False.elim (Bool.false_ne_true (Eq.trans (Eq.symm x) z))
  | audit q f ih =>
    let b := answer p q
    have u : survives s p (f b) := by
      intro v t ag l
      obtain ⟨e,h⟩ := ok v t ag l
      rw [safe] at h
      exact ⟨_, h b (by simp [b,loss])⟩
    rw [depth]
    have := branch f b
    have := ih b s u
    omega
  | vote k f ih =>
    rw [depth]
    by_cases H : seen s < 2
    · obtain ⟨r,b,num,step⟩ := advance s k H
      have u : survives r p (f b) := by
        intro v t ag l
        obtain ⟨e,h⟩ := ok v t (step v ag).1 l
        rw [safe,(step v ag).2] at h
        exact ⟨e,h⟩
      have := branch f b
      have := ih b r u
      omega
    · omega

abbrev Bills := Edge → Nat
def mass (l : Bills) (c : Cut) := l (c,true) + l (c,false)
def total (l : Bills) := mass l 0 + mass l 1 + mass l 2
def bump (l : Bills) (q : Edge) : Bills := fun p => l p + loss (answer (some p) q) false

theorem add_one (l : Bills) (q : Edge) : total (bump l q) = total l + 1 := by
  have h : ∀ (c : Cut) (b : Bool), total (bump (fun _ => 0) (c,b)) = 1 := by decide
  obtain ⟨c,b⟩ := q
  have H := h c b
  simp only [total,mass,bump] at H ⊢
  omega

theorem choose_cut (i j : Idx) (h : i ≠ j) (l : Bills) (e : Nat) (u : total l ≤ 2*e+1) :
    ∃ c, side c i ≠ side c j ∧ mass l c ≤ e := by
  have w : ∀ x y : Idx, x ≠ y →
      (side 0 x ≠ side 0 y ∧ side 1 x ≠ side 1 y) ∨
      (side 1 x ≠ side 1 y ∧ side 2 x ≠ side 2 y) ∨
      (side 0 x ≠ side 0 y ∧ side 2 x ≠ side 2 y) := by decide
  unfold total at u
  rcases w i j h with H|H|H
  · by_cases a : mass l 0 ≤ e
    · exact ⟨0,H.1,a⟩
    · exact ⟨1,H.2,by omega⟩
  · by_cases a : mass l 1 ≤ e
    · exact ⟨1,H.1,a⟩
    · exact ⟨2,H.2,by omega⟩
  · by_cases a : mass l 0 ≤ e
    · exact ⟨0,H.1,a⟩
    · exact ⟨2,H.2,by omega⟩

def live (s : Stage) (e : Nat) (l : Bills) (a : Plan) :=
  ∀ v p t, agrees v s → legal v (some p) t → l p ≤ e → safe v (some p) t (e-l p) a

theorem next_no {s : Stage} {e : Nat} {l : Bills} {q : Edge} {f : Bool → Plan}
    (ok : live s e l (.audit q f)) : live s e (bump l q) (f false) := by
  intro v p t ag leg b
  unfold bump at b ⊢
  have h := ok v p t ag leg (by omega)
  rw [safe] at h
  rw [← Nat.sub_sub]
  exact h false (by omega)
end Evidence
