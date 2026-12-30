import Std

namespace Mutual

-- Without messages, exact agreement on a full product forces constancy.
theorem no_exchange {X Y V : Type} (left : X → V) (right : Y → V)
    (agree : ∀ x y, left x = right y) (x x' : X) (y : Y) :
    left x = left x' :=
  (agree x y).trans (agree x' y).symm

-- A dictionary translates channels, never supplying a premise.
structure Dict (X Y : Type) where
  toLocal : X → Y
  fromLocal : Y → X
  left : ∀ x, fromLocal (toLocal x) = x
  right : ∀ y, toLocal (fromLocal y) = y

variable {X Y : Type}

def Fits (p : Dict X Y) (asked : X → Prop) (reply : X → Y) :=
  ∀ x, asked x → p.toLocal x = reply x

def Can (p : Dict X Y) (facts : X → Prop) (rules : Y → Prop) :=
  ∃ x, facts x ∧ rules (p.toLocal x)

theorem mutual_view (p : Dict X Y) (f : X → Prop) (r : Y → Prop) :
    Can p f r ↔ ∃ y, r y ∧ f (p.fromLocal y) := by
  constructor
  · rintro ⟨x,h,k⟩
    exact ⟨p.toLocal x,k,by rwa [p.left]⟩
  · rintro ⟨y,h,k⟩
    exact ⟨p.fromLocal y,k,by rwa [p.right]⟩

-- A matched pair constructs an actual proof when the offers are genuine.
-- No converse: G could have unrelated proofs.
theorem assemble (p : Dict X Y) (f : X → Prop) (r : Y → Prop)
    (P : X → Prop) (G : Prop)
    (premise : ∀ x, f x → P x) (rule : ∀ y, r y → P (p.fromLocal y) → G)
    (h : Can p f r) : G := by
  obtain ⟨y,hy,hx⟩ := (mutual_view p f r).mp h
  exact rule y hy (premise _ hx)

theorem sound_answer (p : Dict X Y) (f : X → Prop) (r : Y → Prop)
    (asked : X → Prop) (reply : X → Y) (truth : Fits p asked reply)
    (answer : Prop)
    (unanimous : ∀ q, Fits q asked reply → (Can q f r ↔ answer)) :
    Can p f r ↔ answer := unanimous p truth

-- Two compatible dictionaries agree wherever probed. With at most one
-- channel left, surjectivity forces its image. No finiteness assumption.
theorem repair (p q : Dict X Y) (asked : X → Prop) (reply : X → Y)
    (hp : Fits p asked reply) (hq : Fits q asked reply)
    (last : ∀ x y, ¬ asked x → ¬ asked y → x = y) :
    ∀ x, p.toLocal x = q.toLocal x := by
  have agree : ∀ x, asked x → p.toLocal x = q.toLocal x :=
    fun x h => (hp x h).trans (hq x h).symm
  intro x
  by_cases hx : asked x
  · exact agree x hx
  let y := q.fromLocal (p.toLocal x)
  have hy : q.toLocal y = p.toLocal x := q.right _
  have unseen : ¬ asked y := by
    intro h
    have e : y = x := by
      have eq := congrArg p.fromLocal ((agree y h).trans hy)
      simpa only [p.left] using eq
    exact hx (e ▸ h)
  exact hy.symm.trans (congrArg q.toLocal (last y x unseen hx))

theorem repaired_claim (p q : Dict X Y) (f : X → Prop) (r : Y → Prop)
    (asked : X → Prop) (reply : X → Y)
    (hp : Fits p asked reply) (hq : Fits q asked reply)
    (last : ∀ x y, ¬ asked x → ¬ asked y → x = y) :
    Can p f r ↔ Can q f r := by
  have e := funext (repair p q asked reply hp hq last)
  unfold Can
  rw [e]

def identity (X : Type) : Dict X X := ⟨id,id,fun _ => rfl,fun _ => rfl⟩

section LowerBound
variable [DecidableEq X]

def flip (a b x : X) := if x = a then b else if x = b then a else x

theorem involution (a b x : X) : flip a b (flip a b x) = x := by
  by_cases h : a = b
  · subst b
    by_cases k : x = a <;> simp [flip, k]
  by_cases u : x = a
  · subst x
    simp [flip, Ne.symm h]
  by_cases v : x = b
  · subst x
    simp [flip, Ne.symm h]
  simp [flip, u, v]

def swap (a b : X) : Dict X X := ⟨flip a b, flip a b, involution a b, involution a b⟩

-- Identity replies cannot distinguish a swap of two unasked slots. The
-- very same local records then have opposite matched-proof answers.
theorem two_unasked (asked : X → Prop) (a b : X) (ne : a ≠ b)
    (ha : ¬ asked a) (hb : ¬ asked b) :
    Fits (identity X) asked id ∧ Fits (swap a b) asked id ∧
    Can (identity X) (· = a) (· = a) ∧ ¬ Can (swap a b) (· = a) (· = a) := by
  refine ⟨fun _ _ => rfl, ?_, ⟨a,rfl,rfl⟩, ?_⟩
  · intro x h
    have na : x ≠ a := fun e => ha (e ▸ h)
    have nb : x ≠ b := fun e => hb (e ▸ h)
    simp [swap, flip, na, nb]
  · rintro ⟨x,rfl,h⟩
    simp [swap, flip, Ne.symm ne] at h

end LowerBound

-- A claim computable from the two local masks can depend on neither
-- individual mask alone. Use the identity dictionary after calibration.
theorem neither_alone (x : X) :
    ¬ (∃ L : (X → Prop) → Prop, ∀ f r, Can (identity X) f r ↔ L f) ∧
    ¬ (∃ R : (X → Prop) → Prop, ∀ f r, Can (identity X) f r ↔ R r) := by
  have yes : Can (identity X) (fun _ => True) (fun _ => True) := ⟨x,trivial,trivial⟩
  constructor
  · rintro ⟨L,h⟩
    have claim := (h _ _).mp yes
    obtain ⟨_,_,absurd⟩ := (h _ (fun _ => False)).mpr claim
    exact absurd
  · rintro ⟨R,h⟩
    have claim := (h _ _).mp yes
    obtain ⟨_,absurd,_⟩ := (h (fun _ => False) _).mpr claim
    exact absurd

-- With all slots enabled a match always exists, but no fixed pair works
-- under both identity and a swap on two slots.
theorem no_uniform_pair :
    (∀ p : Dict Bool Bool, Can p (fun _ => True) (fun _ => True)) ∧
    ¬ ∃ x y, ∀ p : Dict Bool Bool, p.toLocal x = y := by
  refine ⟨fun _ => ⟨true,trivial,trivial⟩, ?_⟩
  rintro ⟨x,y,h⟩
  have eq := (h (identity Bool)).trans (h (swap true false)).symm
  cases x <;> contradiction

-- The first successful feature in the registered grammar counts 00.
abbrev Row := Bool × Bool

def tally (f : Row → Bool) (xs : List Row) := (xs.filter f).length

def neither (r : Row) := !r.1 && !r.2
def both (r : Row) := r.1 && r.2

theorem balance (xs : List Row) :
    tally Prod.fst xs + tally Prod.snd xs + tally neither xs =
    xs.length + tally both xs := by
  induction xs with
  | nil => rfl
  | cons r xs ih =>
    obtain ⟨a,b⟩ := r
    unfold tally at *
    cases a <;> cases b <;> simp only [List.filter_cons, neither, both, List.length_cons,
      Bool.not_true, Bool.not_false, Bool.true_and, Bool.false_and, if_true,
      Bool.false_eq_true, if_false] <;> omega

theorem decode (xs : List Row) :
    xs.length < tally Prod.fst xs + tally Prod.snd xs + tally neither xs ↔
    ∃ r ∈ xs, both r = true := by
  rw [balance, Nat.lt_add_right_iff_pos]
  simp [tally, List.length_pos_iff, List.filter_eq_nil_iff, both]

-- Equivalence blocks include joint renamings and transcript aliases.
-- Fewer dictionaries alone do not imply a strict gain in this language.
def Expressible (rel : X → X → Prop) (claim : X → Prop) :=
  ∀ x y, rel x y → (claim x ↔ claim y)

theorem retained (old new : X → X → Prop)
    (refines : ∀ x y, new x y → old x y) (claim : X → Prop) :
    Expressible old claim → Expressible new claim :=
  fun h x y e => h x y (refines x y e)

theorem language_gain (old new : X → X → Prop) (eqv : Equivalence new) :
    (∃ p, Expressible new p ∧ ¬ Expressible old p) ↔
    ∃ x y, old x y ∧ ¬ new x y := by
  constructor
  · rintro ⟨p, now, before⟩
    apply Classical.byContradiction
    intro no
    apply before
    intro x y same
    apply now
    exact Classical.byContradiction (fun h => no ⟨x,y,same,h⟩)
  · rintro ⟨x,y,linked,split⟩
    refine ⟨new x, ?_, ?_⟩
    · intro i j h
      exact ⟨fun hi => eqv.trans hi h, fun hj => eqv.trans hj (eqv.symm h)⟩
    · intro h
      exact split ((h x y linked).mp (eqv.refl x))

-- On three channels, one calibration point still leaves a transposition.
-- Any anonymous claim insensitive to this transposition must ignore all
-- relative renamings, since joint renaming can move the anchor.
theorem move_anchor {W : Type} (claim : W → Prop)
    (joint unjoint twist : W → W)
    (inverse : ∀ w, joint (unjoint w) = w)
    (anonymous : ∀ w, claim (joint w) ↔ claim w)
    (hidden : ∀ w, claim (twist w) ↔ claim w) (w : W) :
    claim (unjoint (twist (joint w))) ↔ claim w := by
  have h := anonymous (unjoint (twist (joint w)))
  rw [inverse] at h
  exact h.symm.trans ((hidden (joint w)).trans (anonymous w))

end Mutual
