import Std

namespace Discovery

/- The score q counts distinguished unordered pairs of laws (out of six).
   We know a perfect plan exists and the best favorite-first plan gets m.
   No uniqueness assumption on the plan or its physical first sensor. -/
def value (a b q : Nat) (likes : Bool) := a*q + if likes then b else 0

def admissible (a b m q : Nat) (likes : Bool) : Prop :=
  a*6 ≤ value a b q likes ∧ a*m + b ≤ value a b q likes

instance (a b m q : Nat) (likes : Bool) : Decidable (admissible a b m q likes) := by
  unfold admissible
  infer_instance

theorem frontier {T : Type} (score : T → Nat) (pref : T → Bool)
    (a b m : Nat) (full : ∃ t, score t = 6)
    (best : ∃ t, pref t = true ∧ score t = m)
    (bounds : ∀ t, score t ≤ 6 ∧ (pref t = true → score t ≤ m)) (x : T) :
    (∀ t, value a b (score t) (pref t) ≤ value a b (score x) (pref x)) ↔
      admissible a b m (score x) (pref x) := by
  obtain ⟨u, hu⟩ := full
  obtain ⟨v, hv, hm⟩ := best
  constructor
  · intro h
    have h₁ := h u
    have h₂ := h v
    rw [hu] at h₁
    rw [hm, hv] at h₂
    unfold admissible value at *
    simp at h₂
    exact ⟨Nat.le_trans (Nat.le_add_right _ _) h₁, h₂⟩
  · rintro ⟨h₁, h₂⟩ t
    obtain ⟨st, ht⟩ := bounds t
    cases h : pref t
    · simpa [value] using Nat.le_trans (Nat.mul_le_mul_left a st) h₁
    · simpa [value] using Nat.le_trans (Nat.add_le_add_right
        (Nat.mul_le_mul_left a (ht h)) b) h₂

/-- Cover every nonzero nonnegative integer weight pair, hence rational ratios.
    The five representatives include both pure endpoints and the tie. -/
def representative (a b : Nat) : Nat × Nat :=
  if a = 0 then (0,1) else if b = 0 then (1,0) else
  if b < a then (2,1) else if a = b then (1,1) else (1,2)

set_option maxHeartbeats 4000000 in
theorem five_regions (a b m q : Nat) (likes : Bool)
    (nz : a + b > 0) (hm : m = 5 ∨ m = 6) (hq : q ≤ 6) :
    admissible a b m q likes ↔
    admissible (representative a b).1 (representative a b).2 m q likes := by
  have cases_q : q = 0 ∨ q = 1 ∨ q = 2 ∨ q = 3 ∨ q = 4 ∨ q = 5 ∨ q = 6 := by omega
  rcases hm with rfl | rfl <;>
    rcases cases_q with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
    cases likes <;> simp [admissible, value, representative] <;>
    (repeat' split) <;> simp_all <;> omega

/-- Taking the favorite on a tie, and declining it if it costs one pair,
    is consistent with every preference weight up to the information weight. -/
theorem ambiguous_motive (a b : Nat) :
    (admissible a b 6 6 true ∧ admissible a b 5 6 false) ↔ b ≤ a := by
  simp [admissible, value]
  omega

/-- A favorite-first policy that needlessly loses pairs requires zero
    information weight. If it also ignores a favorite this explains nothing. -/
theorem incompatible (a b m q n r : Nat) (nz : a+b > 0) (loss : q < m)
    :
    ¬ (admissible a b m q true ∧ admissible a b n r false) := by
  rintro ⟨⟨_, h⟩, ⟨_, k⟩⟩
  simp [value] at h k
  by_cases ha : a = 0
  · simp [ha] at k
    omega
  · have lt := Nat.mul_lt_mul_of_pos_left loss (Nat.pos_of_ne_zero ha)
    omega

end Discovery

namespace Discovery

/-- For four worlds this means an exact two-two split. -/
def balanced {W : Type} (f : W → Bool) : Prop :=
  ∀ i j k, f i = f j → f i = f k → i = j ∨ i = k ∨ j = k

def identifies {W S : Type} (read : W → S → Bool) (root : S) (next : Bool → S) :=
  ∀ i j, read i root = read j root →
    read i (next (read i root)) = read j (next (read j root)) → i = j

/-- Works for any sensor alphabet. Worlds are distinct as complete rows.
    In each fiber, choose a site separating its two members if it has two. -/
theorem possible_iff_balanced {W S : Type} (read : W → S → Bool)
    (distinct : ∀ i j, i ≠ j → ∃ s, read i s ≠ read j s) (root : S) :
    (∃ next, identifies read root next) ↔ balanced (fun i => read i root) := by
  constructor
  · rintro ⟨next, good⟩ i j k ij ik
    have pigeon : ∀ x y z : Bool, x = y ∨ x = z ∨ y = z := by decide
    rcases pigeon (read i (next (read i root))) (read j (next (read j root)))
        (read k (next (read k root))) with h | h | h
    · exact Or.inl (good _ _ ij h)
    · exact Or.inr (Or.inl (good _ _ ik h))
    · exact Or.inr (Or.inr (good _ _ (ij.symm.trans ik) h))
  · intro h
    have chooseSite (y : Bool) :
        ∃ s, ∀ i j, read i root = y → read j root = y → read i s = read j s → i = j := by
      by_cases two : ∃ i j, read i root = y ∧ read j root = y ∧ i ≠ j
      · obtain ⟨u,v,hu,hv,ne⟩ := two
        obtain ⟨s,sep⟩ := distinct u v ne
        have cover (w : W) (hw : read w root = y) : u = w ∨ v = w :=
          (h u v w (hu.trans hv.symm) (hu.trans hw.symm)).resolve_left ne
        refine ⟨s, ?_⟩
        intro i j hi hj eq
        rcases cover i hi with rfl | rfl <;> rcases cover j hj with rfl | rfl <;> simp_all
      · exact ⟨root, fun i j hi hj _ => Classical.byContradiction
          fun ne => two ⟨i,j,hi,hj,ne⟩⟩
    obtain ⟨cold,hc⟩ := chooseSite false
    obtain ⟨warm,hw⟩ := chooseSite true
    refine ⟨fun y => if y then warm else cold, ?_⟩
    intro i j h₁ h₂
    rw [← h₁] at h₂
    cases e : read i root
    · exact hc i j e (h₁.symm.trans e) (by simpa [e] using h₂)
    · exact hw i j e (h₁.symm.trans e) (by simpa [e] using h₂)

/-- An unrestricted lookup policy can agree on every observed table
    yet fail on any one omitted table. -/
theorem finite_ambiguity {X Y : Type} [DecidableEq X] (observed : List X)
    (new : X) (fresh : new ∉ observed) (rule : X → Y)
    (passes : X → Y → Prop) (other : Y) (fails : ¬ passes new other) :
    ∃ rival : X → Y, (∀ x ∈ observed, rival x = rule x) ∧ ¬ passes new (rival new) := by
  refine ⟨fun x => if x = new then other else rule x, ?_, by simpa using fails⟩
  intro x hx
  exact if_neg (fun (e : x = new) => fresh (e ▸ hx))

#print axioms possible_iff_balanced
#print axioms five_regions
#print axioms frontier
#print axioms finite_ambiguity
#print axioms ambiguous_motive
#print axioms incompatible
end Discovery

namespace Discovery
/- Exploratory teaching audit. Require a strictly better rating than each
   alternative. Ratings see only the number of hot rows among survivors.
   A has counts (2,3,3) then (0,1,2) and (2,2,1).
   B has counts (1,2,3) then (0,0,1) and (1,2,2). -/
def secondOK (g : Nat → Nat) := g 0 < g 1 ∧ g 2 < g 1
def fitsA (f g : Nat → Nat) := f 3 < f 2 ∧ secondOK g
def fitsB (f g : Nat → Nat) := f 1 < f 2 ∧ f 3 < f 2 ∧ secondOK g

theorem redundant_A (f g : Nat → Nat) : (fitsA f g ∧ fitsB f g) ↔ fitsB f g :=
  ⟨And.right, fun h => ⟨h.2,h⟩⟩

theorem A_insufficient :
    ∃ f g, fitsA f g ∧ ¬ fitsB f g := by
  exact ⟨fun n => 3-n, fun n => if n == 1 then 1 else 0, by
    simp [fitsA, fitsB, secondOK]⟩

/-- Including a reflected A (all readings reversed) is sufficient
    in this restricted class. Neither A nor its reflection alone is. -/
def fitsReflection (f g : Nat → Nat) := f 1 < f 2 ∧ secondOK g

theorem reflection_pair (f g : Nat → Nat) :
    (fitsA f g ∧ fitsReflection f g) ↔ fitsB f g :=
  ⟨fun h => ⟨h.2.1,h.1⟩, fun h => ⟨h.2,h.1,h.2.2⟩⟩

theorem reflection_insufficient :
    ∃ f g, fitsReflection f g ∧ ¬ fitsB f g := by
  exact ⟨fun n => n, fun n => if n == 1 then 1 else 0, by simp [fitsReflection, fitsB, secondOK]⟩

#print axioms redundant_A
#print axioms A_insufficient
#print axioms reflection_pair
#print axioms reflection_insufficient
end Discovery
