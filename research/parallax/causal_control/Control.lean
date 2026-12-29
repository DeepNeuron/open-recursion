import Std

namespace Control

def toggle (b x : Bool) := if b then !x else x

def parity : List Bool → Bool
  | [] => false
  | a :: xs => toggle a (parity xs)

def result (b : Bool) (xs : List Bool) := toggle b (parity xs)

/-- For every position and every fixed context, switching just this action
    reverses the terminal outcome. Only words of length n are considered. -/
def Decisive (f : List Bool → Bool) (n : Nat) : Prop :=
  ∀ p q : List Bool, p.length + 1 + q.length = n →
    f (p ++ true :: q) = !f (p ++ false :: q)

theorem toggle_neg (b x : Bool) : toggle b (!x) = !toggle b x := by
  cases b <;> rfl

theorem parity_edge (p q : List Bool) :
    parity (p ++ true :: q) = !parity (p ++ false :: q) := by
  induction p with
  | nil => rfl
  | cons a p ih => simp only [List.cons_append, parity, ih, toggle_neg]

theorem result_edge (b : Bool) (n : Nat) : Decisive (result b) n := by
  intro p q _
  simp only [result, parity_edge, toggle_neg]

theorem canonical (xs : List Bool) (f : List Bool → Bool)
    (h : Decisive f xs.length) :
    f xs = result (f (List.replicate xs.length false)) xs := by
  induction xs generalizing f with
  | nil => cases h0 : f [] <;> simp [result, parity, toggle, h0]
  | cons a xs ih =>
    have tail : Decisive (fun ys => f (false :: ys)) xs.length := by
      intro p q hp
      exact h (false :: p) q (by simp only [List.length_cons]; omega)
    have recStep := ih _ tail
    have first := h [] xs (by simp; omega)
    simp only [List.nil_append] at first
    simp only [List.length_cons, List.replicate_succ]
    cases a
    · exact recStep
    · rw [first, recStep]
      simp only [result, parity, toggle_neg]
      exact (toggle_neg _ _).symm

theorem classification (f : List Bool → Bool) (n : Nat) :
    Decisive f n ↔ ∃ b, ∀ xs : List Bool, xs.length = n → f xs = result b xs := by
  constructor
  · intro h
    refine ⟨f (List.replicate n false), ?_⟩
    intro xs hx
    subst n
    exact canonical xs f h
  · rintro ⟨b, hb⟩ p q hp
    rw [hb _ (by simp; omega), hb _ (by simp; omega)]
    exact result_edge b n p q hp

theorem parity_zero (n : Nat) : parity (List.replicate n false) = false := by
  induction n with
  | zero => rfl
  | succ n ih => rw [List.replicate_succ]; exact ih

theorem orientation (n : Nat) (b : Bool) :
    result b (List.replicate n false) = b := by
  cases b <;> simp [result, parity_zero, toggle]

-- Last move can correct any prefix once orientation is known.
theorem parity_snoc (xs : List Bool) (a : Bool) :
    parity (xs ++ [a]) = toggle a (parity xs) := by
  induction xs with
  | nil => rfl
  | cons b xs ih =>
    simp only [List.cons_append, parity, ih]
    cases a <;> cases b <;> rfl

theorem correct_last (xs : List Bool) (b goal : Bool) :
    result b (xs ++ [toggle goal (result b xs)]) = goal := by
  simp only [result, parity_snoc]
  cases goal <;> cases b <;> cases parity xs <;> rfl

variable {W S : Type}

def Identifies (signal : W → S) (bit : W → Bool) : Prop :=
  ∀ u v, signal u = signal v → bit u = bit v

def Forces (signal : W → S) (bit : W → Bool) (n : Nat) (goal : Bool) : Prop :=
  ∃ plan : S → List Bool, (∀ s, (plan s).length = n) ∧
    ∀ w, result (bit w) (plan (signal w)) = goal

theorem recover (b : Bool) (xs : List Bool) :
    toggle (result b xs) (parity xs) = b := by
  unfold result
  cases b <;> cases parity xs <;> rfl

theorem enforce_iff (signal : W → S) (bit : W → Bool) (k : Nat) (goal : Bool) :
    Forces signal bit (k+1) goal ↔ Identifies signal bit := by
  constructor
  · rintro ⟨plan, _, win⟩ u v huv
    have hu := recover (bit u) (plan (signal u))
    have hv := recover (bit v) (plan (signal v))
    rw [win, huv] at hu
    rw [win] at hv
    exact hu.symm.trans hv
  · intro h
    classical
    let decode := fun s => decide (∃ w, signal w = s ∧ bit w = true)
    have hd : ∀ w, decode (signal w) = bit w := by
      intro w
      apply Bool.eq_iff_iff.mpr
      simp only [decode, decide_eq_true_eq]
      constructor
      · rintro ⟨v, hv, he⟩
        exact (h v w hv).symm.trans he
      · exact fun he => ⟨w, rfl, he⟩
    let xs := List.replicate k false
    refine ⟨fun s => xs ++ [toggle goal (result (decode s) xs)], ?_, ?_⟩
    · intro s
      simp [xs]
    · intro w
      simp only [hd]
      exact correct_last xs (bit w) goal

-- Transfer the criterion to any family satisfying the single-flip test.
theorem decisive_control (signal : W → S) (f : W → List Bool → Bool)
    (k : Nat) (goal : Bool) (h : ∀ w, Decisive (f w) (k+1)) :
    (∃ plan : S → List Bool, (∀ s, (plan s).length = k+1) ∧
      ∀ w, f w (plan (signal w)) = goal) ↔
    Identifies signal (fun w => f w (List.replicate (k+1) false)) := by
  rw [← enforce_iff _ _ k goal]
  have eqn (w : W) (xs : List Bool) (hx : xs.length = k+1) :
      f w xs = result (f w (List.replicate (k+1) false)) xs := by
    have witness := canonical xs (f w) (by rw [hx]; exact h w)
    rwa [hx] at witness
  constructor
  · rintro ⟨plan, len, win⟩
    exact ⟨plan, len, fun w => (eqn w _ (len _)).symm.trans (win w)⟩
  · rintro ⟨plan, len, win⟩
    exact ⟨plan, len, fun w => (eqn w _ (len _)).trans (win w)⟩

theorem hidden (k : Nat) (goal : Bool) :
    ¬ Forces (fun _ : Bool => ()) id (k+1) goal := by
  rw [enforce_iff]
  exact fun h => Bool.false_ne_true (h false true rfl)

theorem revealed (k : Nat) (goal : Bool) : Forces id (id : Bool → Bool) (k+1) goal := by
  rw [enforce_iff]
  exact fun _ _ he => he

theorem zero_control : ¬ Forces id (id : Bool → Bool) 0 true := by
  rintro ⟨plan, len, win⟩
  have w := win false
  simp only [id] at w
  rw [List.eq_nil_of_length_eq_zero (len false)] at w
  contradiction

-- One success per pair for every fixed seed. The same plan must be
-- used in both worlds, and the two worlds must be equally likely.
def hit (b goal : Bool) (xs : List Bool) : Nat := if result b xs = goal then 1 else 0

theorem fair (plans : List (List Bool)) (goal : Bool) :
    (plans.map (fun x => hit false goal x + hit true goal x)).sum = plans.length := by
  induction plans with
  | nil => rfl
  | cons xs plans ih =>
    have one : hit false goal xs + hit true goal xs = 1 := by
      unfold hit result
      cases goal <;> cases parity xs <;> decide
    simp only [List.map_cons, List.sum_cons, one, ih, List.length_cons, Nat.add_comm 1]

#print axioms classification
#print axioms orientation
#print axioms correct_last
#print axioms enforce_iff
#print axioms decisive_control
#print axioms hidden
#print axioms revealed
#print axioms zero_control
#print axioms fair
end Control
