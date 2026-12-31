import Lower
namespace Evidence

def pack (a b c d : Bool) : Votes :=
  fun i => if i = 0 then a else if i = 1 then b else if i = 2 then c else d

theorem restore (v : Votes) : pack (v 0) (v 1) (v 2) (v 3) = v := by
  funext i
  have h := (by decide : ∀ k : Idx, k=0 ∨ k=1 ∨ k=2 ∨ k=3) i
  rcases h with rfl|rfl|rfl|rfl <;> rfl

def query (a b c : Bool) : Edge :=
   (if a=b then 0 else if a=c then 1 else 2,true)
def decideVote (a b c d linked : Bool) : Bool :=
  if a=b ∧ a=c ∨ a=b ∧ a=d ∨ a=c ∧ a=d then a
  else if b=c ∧ b=d then b
  else if linked then !a else a

def valid (v : Votes) (p : Option Edge) (t : Bool) : Bool :=
  (List.range 4).all fun i => (List.range 4).all fun j =>
    let x : Idx := ⟨i%4,by omega⟩
    let y : Idx := ⟨j%4,by omega⟩
    x==y || v x==t || v y==t || p.any fun e => inside e x && inside e y

theorem outcome (v : Votes) (p : Option Edge) (t : Bool) (h : legal v p t) :
    decideVote (v 0) (v 1) (v 2) (v 3) (answer p (query (v 0) (v 1) (v 2))) = t := by
  have tab : ∀ a b c d t : Bool, ∀ p ∈ [none,some (0,true),some (0,false),
      some (1,true),some (1,false),some (2,true),some (2,false)],
      valid (pack a b c d) p t = true →
      decideVote a b c d (answer p (query a b c)) = t := by decide +kernel
  apply tab
  · cases p with
    | none => simp
    | some e =>
      obtain ⟨k,b⟩ := e
      have r := (by decide : ∀ k : Cut, k=0 ∨ k=1 ∨ k=2) k
      rcases r with rfl|rfl|rfl <;> cases b <;> decide
  · rw [restore]
    simp only [valid,List.all_eq_true,Bool.or_eq_true,beq_iff_eq]
    intro i _ j _
    let x : Idx := ⟨i%4,by omega⟩
    let y : Idx := ⟨j%4,by omega⟩
    by_cases eq : x=y
    · exact .inl (.inl (.inl eq))
    by_cases a : v x=t
    · exact .inl (.inl (.inr a))
    by_cases b : v y=t
    · exact .inl (.inr b)
    obtain ⟨edge,rfl,hx,hy⟩ := h x y eq a b
    exact .inr (by change (inside edge x && inside edge y) = true; rw [hx,hy]; rfl)

def repeatAudit (q : Edge) (f : Bool → Plan) : Nat → Nat → Nat → Plan
  | 0, y, n => f (decide (n < y))
  | k+1, y, n => .audit q (fun b => if b then repeatAudit q f k (y+1) n
                                     else repeatAudit q f k y (n+1))

theorem repeat_depth (q : Edge) (f : Bool → Plan) (d : Nat) (h : ∀ b, depth (f b) ≤ d)
    (k y n : Nat) : depth (repeatAudit q f k y n) ≤ d+k := by
  induction k generalizing y n with
  | zero => exact h _
  | succ k ih =>
    simp only [repeatAudit,depth, Bool.false_eq_true, ↓reduceIte]
    have := ih y (n+1)
    have := ih (y+1) n
    omega

theorem repeat_safe (v : Votes) (p : Option Edge) (t : Bool) (q : Edge) (f : Bool → Plan)
    (k y n e : Nat)
    (margin : if answer p q then n+2*e < y+k else y+2*e < n+k)
    (h : ∀ g ≤ e, safe v p t g (f (answer p q))) :
    safe v p t e (repeatAudit q f k y n) := by
  induction k generalizing y n e with
  | zero =>
    rw [repeatAudit]
    have eq : decide (n < y) = answer p q := by
      cases a : answer p q <;> simp [a] at margin ⊢ <;> omega
    rw [eq]
    exact h e (by omega)
  | succ k ih =>
    rw [repeatAudit,safe]
    intro b bill
    cases b <;> simp only [Bool.false_eq_true, ↓reduceIte] <;>
      apply ih _ _ _ _ (fun g u => h g (by omega)) <;>
      cases a : answer p q <;> simp [a,loss] at margin bill ⊢ <;> omega

def policy (e : Nat) : Plan :=
  .vote 0 fun a => .vote 1 fun b => .vote 2 fun c => .vote 3 fun d =>
    repeatAudit (query a b c) (fun z => .done (decideVote a b c d z)) (2*e+1) 0 0

theorem upper (e : Nat) : solves e (policy e) := by
  intro v p t h
  simp only [policy,safe]
  apply repeat_safe
  · split <;> omega
  · intro g _
    exact outcome v p t h

theorem at_most (e : Nat) : depth (policy e) ≤ 2*e+5 := by
  have h (a b c d : Bool) := repeat_depth (query a b c)
    (fun z => .done (decideVote a b c d z)) 0 (fun _ => Nat.le_refl 0) (2*e+1) 0 0
  simp only [Nat.zero_add] at h
  have step (i : Idx) (f : Bool → Plan) (k : Nat) (r : ∀ b, depth (f b) ≤ k) :
      depth (.vote i f) ≤ k+1 := by
    rw [depth]; have := r false; have := r true; omega
  exact step 0 _ (2*e+4) (fun a => step 1 _ (2*e+3) (fun b =>
    step 2 _ (2*e+2) (fun c => step 3 _ (2*e+1) (h a b c))))

theorem optimum (e : Nat) :
    (∃ a, solves e a ∧ depth a = 2*e+5) ∧
    ∀ a, solves e a → 2*e+5 ≤ depth a :=
  ⟨⟨policy e,upper e,Nat.le_antisymm (at_most e) (lower _ e (upper e))⟩,
   fun a => lower a e⟩
end Evidence
#print axioms Evidence.criterion
#print axioms Evidence.optimum
