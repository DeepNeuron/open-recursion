import Mutual

/- Ordered recurrence, source ambiguity and the right to withhold.
   The Python census uses eight positions. The structural results do not. -/
namespace Affinity

variable {I A B : Type}

/-- Positions survive erasure. Only identity of revisited nodes is retained. -/
def shape (x : I → A) (i j : I) : Prop := x i = x j

def Used (x : I → A) := {a : A // ∃ i, x i = a}
def visit (x : I → A) (i : I) : Used x := ⟨x i, i, rfl⟩

def Renaming (x : I → A) (y : I → B) : Prop :=
  ∃ (f : Used x → Used y) (g : Used y → Used x),
    (∀ a, g (f a) = a) ∧ (∀ b, f (g b) = b) ∧ ∀ i, f (visit x i) = visit y i

private theorem onto (x : I → A) (a : Used x) : ∃ i, visit x i = a := by
  obtain ⟨i,h⟩ := a.property
  exact ⟨i,Subtype.ext h⟩

private theorem transport (x : I → A) (y : I → B) (h : shape x = shape y) :
    ∃ f : Used x → Used y, ∀ i, f (visit x i) = visit y i := by
  refine ⟨fun a => visit y (Classical.choose (onto x a)), ?_⟩
  intro i
  apply Subtype.ext
  let j := Classical.choose (onto x (visit x i))
  change shape y j i
  rw [← h]
  exact congrArg Subtype.val (Classical.choose_spec (onto x (visit x i)))

-- No structure invariant under arbitrary renaming of visited nodes is lost.
theorem maximal (x : I → A) (y : I → B) : shape x = shape y ↔ Renaming x y := by
  constructor
  · intro h
    obtain ⟨f,hf⟩ := transport x y h
    obtain ⟨g,hg⟩ := transport y x h.symm
    refine ⟨f,g,?_,?_,hf⟩
    · intro a
      obtain ⟨i,rfl⟩ := onto x a
      rw [hf,hg]
    · intro b
      obtain ⟨i,rfl⟩ := onto y b
      rw [hg,hf]
  · rintro ⟨f,g,hg,_,hf⟩
    funext i j
    apply propext
    constructor
    · intro e
      have eq : visit x i = visit x j := Subtype.ext e
      exact congrArg Subtype.val ((hf i).symm.trans ((congrArg f eq).trans (hf j)))
    · intro e
      have eq : visit y i = visit y j := Subtype.ext e
      rw [← hf,← hf] at eq
      have t := congrArg g eq
      rw [hg,hg] at t
      exact congrArg Subtype.val t

-- Specialize IX's preview theorem. A Boolean property is readable exactly
-- when no renamed accounts in the candidate family disagree about it.
theorem identifiable {W : Type} (tell : W → I → A) (direct : W → Bool) :
    Mutual.Preview.Enough (fun w => shape (tell w)) (fun _ : Unit => direct) ↔
    ∀ u v, Renaming (tell u) (tell v) → direct u = direct v := by
  rw [Mutual.Preview.supported]
  simp only [maximal, forall_const]

/- Raw counts on equally weighted elementary histories. For uniform
   sequential sampling the model needs equal degrees on each side of
   the incidence relation. No regularity is needed to exchange sums. -/
def mass {T : Type} (ts : List T) (f : T → Nat) := (ts.map f).sum

private theorem add_mass (ts : List A) (f g : A → Nat) :
    mass ts (fun a => f a + g a) = mass ts f + mass ts g := by
  induction ts with
  | nil => rfl
  | cons a ts ih =>
    simp only [mass, List.map_cons,List.sum_cons] at *
    omega

private theorem swap_mass (xs : List A) (es : List B) (w : A → B → Nat) :
    mass xs (fun x => mass es (w x)) = mass es (fun e => mass xs (fun x => w x e)) := by
  induction xs with
  | nil =>
    induction es with
    | nil => rfl
    | cons e es ih =>
      simp only [mass, List.map_nil, List.sum_nil, List.map_cons,
        List.sum_cons, Nat.zero_add] at *
      exact ih
  | cons x xs ih =>
    change mass es (w x) + mass xs _ =
      mass es (fun e => w x e + mass xs (fun z => w z e))
    rw [ih, add_mass]

variable {E : Type}
def paths (edge : A → E → Bool) (test : A → A → Nat) (x : A) (e : E) (y : A) :=
  if edge x e && edge y e then test x y else 0

-- A direct reference, link, report and a common link, reference, report
-- agree on EVERY nonnegative integer statistic, including pair indicators.
theorem shared_plan (xs : List A) (es : List E) (edge : A → E → Bool)
    (test : A → A → Nat) :
    mass xs (fun x => mass es (fun e => mass xs (paths edge test x e))) =
    mass es (fun e => mass xs (fun x => mass xs (paths edge test x e))) :=
  swap_mass xs es (fun x e => mass xs (paths edge test x e))

def overlap (es : List E) (edge : A → E → Bool) (x y : A) :=
  mass es (fun e => if edge x e && edge y e then 1 else 0)

theorem direction_lost (es : List E) (edge : A → E → Bool) (x y : A) :
    overlap es edge x y = overlap es edge y x := by
  simp only [overlap, Bool.and_comm]

-- Scale equal-prior cell masses by 88200. An independent cell
-- weighs 4 and a copied cell weighs 7k for k shared links. Even a
-- rule using the entire pair can only pick one of these in a cell.
theorem cell_optimal (k : Nat) (predictCopy : Bool) :
    (if predictCopy then 7*k else 4) ≤ (if k > 0 then 7*k else 4) := by
  split <;> split <;> omega

-- Conditional on the separately enumerated histogram. For each bin,
-- a,b,c,d count how many pairs a classifier labels "copy". No need
-- for that classifier to be a function of overlap alone.
def correct (a b c d : Nat) :=
  4 * ((6300-a) + (3360-b) + (1260-c) + (105-d)) + 7 * (b + 2*c + 4*d)

theorem sharp_accuracy (a b c d : Nat) (ha : a ≤ 6300) (hb : b ≤ 3360)
    (hc : c ≤ 1260) (hd : d ≤ 105) :
    14 * correct a b c d ≤ 11 * 88200 ∧
    (14 * correct a b c d = 11 * 88200 ↔
      a = 0 ∧ b = 3360 ∧ c = 1260 ∧ d = 105) := by
  unfold correct
  omega

-- Allow a recipient to see the reference and decline to use it.
-- In N cases let a have access and r of those retain a link (r ≤ a ≤ N).
-- All other reports follow the independent law. Weights share a denominator.
def mix (n a r k : Nat) := (n-a)*4 + (a-r)*4 + r*(7*k)

-- Every feasible access count from r through n fits the complete law.
-- Conversely, equality even at zero overlap forces equal retention counts.
theorem voluntary (n a r b s : Nat)
    (ra : r ≤ a) (an : a ≤ n) (sb : s ≤ b) (bn : b ≤ n) :
    mix n a r = mix n b s ↔ r = s := by
  constructor
  · intro h
    have z := congrFun h 0
    simp [mix] at z
    omega
  · rintro rfl
    funext k
    unfold mix
    omega

-- Two disjoint inputs, one with positive self-overlap, give a separating
-- experiment against a fixed plan, at the level of support.
theorem intervention (es : List E) (edge : A → E → Bool) (x z : A)
    (positive : 0 < overlap es edge x x) (apart : overlap es edge z x = 0) :
    ¬ ∃ fixed : A → Nat, ∀ a b, overlap es edge a b = fixed b := by
  rintro ⟨f,h⟩
  rw [h] at positive apart
  omega

-- A relay that responds to each new input survives even adaptive probes.
-- An oracle returns a whole row of weights, stronger than one sample.
def ask {Q R : Type} (policy : List R → Q) (oracle : Q → R) :
    Nat → List R → List R
  | 0, hist => hist
  | n+1, hist => ask policy oracle n (oracle (policy hist) :: hist)

theorem relay {Q R Message : Type} (choose : List R → Q) (direct : Q → R)
    (send : Q → Message) (receive : Message → R)
    (faithful : ∀ q, receive (send q) = direct q) (n : Nat) (h : List R) :
    ask choose direct n h = ask choose (receive ∘ send) n h := by
  have eq : receive ∘ send = direct := funext faithful
  rw [eq]

-- Back to IX. One bit controls whether two threads cross or nest.
open Mutual Mutual.Move
def story (bit : Bool) : Fin 4 → Bool :=
  fun i => if i.val = 0 then false else if i.val = 1 then true
           else if i.val = 2 then bit else !bit

theorem readable (b : Bool) : shape (story b) 1 2 ↔ b = true := by
  cases b <;> unfold shape <;> decide

def report (p : Pair) (a b : Move) := shape (story (interact p a b).1.gift)

-- The same public form can result from independent revision or learning.
-- Even their private histories disagree. Changing the offered contribution
-- separates those two responses if the commands are held fixed.
theorem fork (x y : Person) (h : y.gift = !x.gift) :
    report (x,y) revise keep = report (x,y) invite invite ∧
    (interact (x,y) revise keep).1.past ≠ (interact (x,y) invite invite).1.past ∧
    report (x,{y with gift := x.gift}) revise keep ≠
      report (x,{y with gift := x.gift}) invite invite := by
  refine ⟨?_,?_,?_⟩
  · change shape (story (!x.gift)) = shape (story y.gift)
    rw [h]
  · simp [interact,evolve,effect]
  · change shape (story (!x.gift)) ≠ shape (story x.gift)
    intro e
    have t := congrFun (congrFun e 1) 2
    have s := Iff.of_eq t
    rw [readable, readable] at s
    cases hx : x.gift <;> simp [hx] at s

-- If the writer lets a private bit control the order, replacing all
-- the labels does not restore IX's restricted privacy guarantee.
theorem leak (x : Person) (other : Bool) :
    shape (story (evolve x other invite).privateBit) 1 2 ↔ x.privateBit ≠ other := by
  rw [readable]
  simp [evolve]

#print axioms maximal
#print axioms identifiable
#print axioms shared_plan
#print axioms direction_lost
#print axioms cell_optimal
#print axioms sharp_accuracy
#print axioms voluntary
#print axioms intervention
#print axioms relay
#print axioms readable
#print axioms fork
#print axioms leak
end Affinity
